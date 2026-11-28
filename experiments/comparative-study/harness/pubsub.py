"""Publisher and subscriber for each transport.

Usage:
  python3 pubsub.py sub TRANSPORT MODE RATE OUT.json [opts]
  python3 pubsub.py pub TRANSPORT MODE RATE [opts]
TRANSPORT: mqtt | zenoh | ros2 | mpcc     MODE: raw | msp
Options are key=value:
  port=     subscriber's port (Zenoh, MPCC) or the broker port (MQTT)
  ports=    publisher only: comma-separated subscriber ports for fan-out (Zenoh, MPCC)
  subs=N    publisher only: number of subscribers to wait for (ROS 2)
  name=     subscriber node name suffix (ROS 2)
  tls=DIR   mutual TLS with DIR/{ca,server,client}.{pem,key} (MQTT, Zenoh, MPCC); ROS 2 uses SROS2
  ready=PATH  subscriber touches it when subscribed
"""
import ssl
import asyncio
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (QUEUE_BOUND, DURATION_S, WARMUP_S, Consumer, Pacer, end_payload,  # noqa: E402
                    now_ns, payload, trace, write)

TOPIC = "msp/bench"


def opts(argv):
    return dict(a.split("=", 1) for a in argv)


def pub_ports(o):
    return [int(p) for p in o.get("ports", o.get("port", "")).split(",") if p]


def tls_files(o, role):
    d = o["tls"]
    return os.path.join(d, "ca.pem"), os.path.join(d, f"{role}.pem"), os.path.join(d, f"{role}.key")


def ready(o):
    if "ready" in o:
        open(o["ready"], "w").close()


def run_publisher(send, rate, mode, flush=lambda: None):
    events, n_warm, n = trace(rate)
    pacer = Pacer(rate)
    for idx, value, flags in events:
        pacer.wait()
        send(payload(mode, idx, value, flags, now_ns()))
    flush()
    time.sleep(0.5)
    for _ in range(3):
        try:
            send(end_payload())
        except OSError:      # subscriber already closed after the first END
            break
        time.sleep(0.05)
    flush()


def wait_done(consumer, timeout):
    t0 = time.monotonic()
    while not consumer.done and time.monotonic() - t0 < timeout:
        time.sleep(0.01)


def finish(consumer, rate, out, t0):
    _, n_warm, n = trace(rate)
    write(out, consumer.metrics(n_warm, n, rate, time.monotonic() - t0))


# ------------------------------------------------------------------ MQTT (Mosquitto, QoS 1)

def mqtt_client(o):
    import paho.mqtt.client as mqtt
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    c.max_inflight_messages_set(QUEUE_BOUND)
    c.max_queued_messages_set(QUEUE_BOUND)
    if "tls" in o:
        ca, cert, key = tls_files(o, "client")
        c.tls_set(ca_certs=ca, certfile=cert, keyfile=key, tls_version=ssl.PROTOCOL_TLS_CLIENT)
    return c


def mqtt_sub(mode, rate, out, o):
    c = mqtt_client(o)
    consumer = Consumer(mode)
    c.on_message = lambda cl, ud, msg: consumer.on_message(msg.payload)
    c.connect("127.0.0.1", int(o["port"]))
    c.subscribe(TOPIC, qos=1)
    c.loop_start()
    time.sleep(0.5)
    ready(o)
    t0 = time.monotonic()
    wait_done(consumer, WARMUP_S + DURATION_S + 30)
    c.loop_stop()
    finish(consumer, rate, out, t0)


def mqtt_pub(mode, rate, o):
    c = mqtt_client(o)
    c.connect("127.0.0.1", int(o["port"]))
    c.loop_start()
    time.sleep(0.3)
    run_publisher(lambda b: c.publish(TOPIC, b, qos=1), rate, mode)
    time.sleep(0.5)
    c.loop_stop()
    c.disconnect()


# ------------------------------------------------------------------ Zenoh (peer, reliable, blocking)

def zenoh_session(o, listen):
    import zenoh
    conf = zenoh.Config()
    conf.insert_json5("mode", '"peer"')
    conf.insert_json5("scouting/multicast/enabled", "false")
    proto = "tls" if "tls" in o else "tcp"
    if "tls" in o:
        ca, scert, skey = tls_files(o, "server")
        _, ccert, ckey = tls_files(o, "client")
        for k, v in (("root_ca_certificate", ca), ("listen_certificate", scert),
                     ("listen_private_key", skey), ("connect_certificate", ccert),
                     ("connect_private_key", ckey)):
            conf.insert_json5(f"transport/link/tls/{k}", f'"{v}"')
        conf.insert_json5("transport/link/tls/enable_mtls", "true")
        conf.insert_json5("transport/link/tls/verify_name_on_connect", "true")
    if listen:
        conf.insert_json5("listen/endpoints", f'["{proto}/127.0.0.1:{o["port"]}"]')
    else:
        eps = ",".join(f'"{proto}/127.0.0.1:{p}"' for p in pub_ports(o))
        conf.insert_json5("listen/endpoints", '["tcp/127.0.0.1:0"]')
        conf.insert_json5("connect/endpoints", f"[{eps}]")
    return zenoh.open(conf)


def zenoh_sub(mode, rate, out, o):
    s = zenoh_session(o, listen=True)
    consumer = Consumer(mode)
    sub = s.declare_subscriber(TOPIC, lambda sample: consumer.on_message(sample.payload.to_bytes()))
    time.sleep(0.5)
    ready(o)
    t0 = time.monotonic()
    wait_done(consumer, WARMUP_S + DURATION_S + 30)
    sub.undeclare()
    s.close()
    finish(consumer, rate, out, t0)


def zenoh_pub(mode, rate, o):
    import zenoh
    s = zenoh_session(o, listen=False)
    pub = s.declare_publisher(TOPIC, congestion_control=zenoh.CongestionControl.BLOCK,
                              reliability=zenoh.Reliability.RELIABLE)
    time.sleep(1.0)
    run_publisher(pub.put, rate, mode)
    time.sleep(0.5)
    pub.undeclare()
    s.close()


# ------------------------------------------------------------------ ROS 2 (rclpy, reliable, keep-last 1000)

def ros_qos():
    from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
    return QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=QUEUE_BOUND,
                      reliability=ReliabilityPolicy.RELIABLE)


def ros2_sub(mode, rate, out, o):
    import threading
    import rclpy
    from std_msgs.msg import UInt8MultiArray
    rclpy.init()
    node = rclpy.create_node("msp_bench_sub" + o.get("name", ""))
    consumer = Consumer(mode)
    node.create_subscription(UInt8MultiArray, TOPIC.replace("/", "_"),
                             lambda m: consumer.on_message(bytes(m.data)), ros_qos())
    spin = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spin.start()
    time.sleep(1.0)
    ready(o)
    t0 = time.monotonic()
    wait_done(consumer, WARMUP_S + DURATION_S + 30)
    finish(consumer, rate, out, t0)
    node.destroy_node()
    rclpy.try_shutdown()


def ros2_pub(mode, rate, o):
    import rclpy
    from std_msgs.msg import UInt8MultiArray
    rclpy.init()
    node = rclpy.create_node("msp_bench_pub")
    pub = node.create_publisher(UInt8MultiArray, TOPIC.replace("/", "_"), ros_qos())
    t0 = time.monotonic()
    while pub.get_subscription_count() < int(o.get("subs", 1)) and time.monotonic() - t0 < 20:
        time.sleep(0.05)
    time.sleep(1.0)  # let both sides finish matching (DDS matches each side separately)

    def send(b):
        m = UInt8MultiArray()
        m.data = b
        pub.publish(m)
    run_publisher(send, rate, mode)
    time.sleep(0.5)
    node.destroy_node()
    rclpy.try_shutdown()


# ------------------------------------------------------------------ MPCC over loopback TCP (no broker)
# Instrumentation prefix + MPCC frame, length-delimited by a 4-byte big-endian size so the
# same bytes as the other transports' messages are delivered.

def mpcc_sub(mode, rate, out, o):
    consumer = Consumer(mode)

    async def handle(reader, writer):
        try:
            while not consumer.done:
                size = int.from_bytes(await reader.readexactly(4), "big")
                consumer.on_message(await reader.readexactly(size))
        except asyncio.IncompleteReadError:
            pass
        writer.close()

    async def main():
        ctx = None
        if "tls" in o:
            ca, cert, key = tls_files(o, "server")
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.minimum_version = ssl.TLSVersion.TLSv1_3
            ctx.load_cert_chain(cert, key)
            ctx.load_verify_locations(ca)
            ctx.verify_mode = ssl.CERT_REQUIRED
        server = await asyncio.start_server(handle, "127.0.0.1", int(o["port"]),
                                            limit=QUEUE_BOUND * 128, ssl=ctx)
        ready(o)
        t0 = time.monotonic()
        while not consumer.done and time.monotonic() - t0 < WARMUP_S + DURATION_S + 30:
            await asyncio.sleep(0.01)
        server.close()
        return t0
    t0 = asyncio.run(main())
    finish(consumer, rate, out, t0)


def mpcc_pub(mode, rate, o):
    """MPCC has no broker: fan-out means one connection per subscriber, written in turn."""
    import socket
    socks = []
    for port in pub_ports(o):
        s = socket.create_connection(("127.0.0.1", port))
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        if "tls" in o:
            ca, cert, key = tls_files(o, "client")
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.minimum_version = ssl.TLSVersion.TLSv1_3
            ctx.load_cert_chain(cert, key)
            ctx.load_verify_locations(ca)
            s = ctx.wrap_socket(s, server_hostname="127.0.0.1")
        socks.append(s)

    def send(b):
        frame = len(b).to_bytes(4, "big") + b
        for s in socks:
            s.sendall(frame)
    run_publisher(send, rate, mode)
    for s in socks:
        s.close()


SUBS = {"mqtt": mqtt_sub, "zenoh": zenoh_sub, "ros2": ros2_sub, "mpcc": mpcc_sub}
PUBS = {"mqtt": mqtt_pub, "zenoh": zenoh_pub, "ros2": ros2_pub, "mpcc": mpcc_pub}

if __name__ == "__main__":
    role, transport, mode, rate = sys.argv[1:5]
    if role == "sub":
        SUBS[transport](mode, int(rate), sys.argv[5], opts(sys.argv[6:]))
    else:
        PUBS[transport](mode, int(rate), opts(sys.argv[5:]))
