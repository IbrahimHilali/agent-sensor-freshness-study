"""Publisher and subscriber for each transport.

Usage:
  python3 pubsub.py sub TRANSPORT MODE RATE OUT.json [opts]
  python3 pubsub.py pub TRANSPORT MODE RATE [opts]
TRANSPORT: mqtt | zenoh | ros2 | mpcc     MODE: raw | msp
Options are key=value: port=, ready=PATH (subscriber touches it when subscribed).
"""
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

def mqtt_client():
    import paho.mqtt.client as mqtt
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    c.max_inflight_messages_set(QUEUE_BOUND)
    c.max_queued_messages_set(QUEUE_BOUND)
    return c


def mqtt_sub(mode, rate, out, o):
    c = mqtt_client()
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
    c = mqtt_client()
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
    ep = f'["tcp/127.0.0.1:{o["port"]}"]'
    if listen:
        conf.insert_json5("listen/endpoints", ep)
    else:
        conf.insert_json5("listen/endpoints", '["tcp/127.0.0.1:0"]')
        conf.insert_json5("connect/endpoints", ep)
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
    node = rclpy.create_node("msp_bench_sub")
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
    while pub.get_subscription_count() < 1 and time.monotonic() - t0 < 10:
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
        server = await asyncio.start_server(handle, "127.0.0.1", int(o["port"]),
                                            limit=QUEUE_BOUND * 128)
        ready(o)
        t0 = time.monotonic()
        while not consumer.done and time.monotonic() - t0 < WARMUP_S + DURATION_S + 30:
            await asyncio.sleep(0.01)
        server.close()
        return t0
    t0 = asyncio.run(main())
    finish(consumer, rate, out, t0)


def mpcc_pub(mode, rate, o):
    import socket
    s = socket.create_connection(("127.0.0.1", int(o["port"])))
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    run_publisher(lambda b: s.sendall(len(b).to_bytes(4, "big") + b), rate, mode)
    s.close()


SUBS = {"mqtt": mqtt_sub, "zenoh": zenoh_sub, "ros2": ros2_sub, "mpcc": mpcc_sub}
PUBS = {"mqtt": mqtt_pub, "zenoh": zenoh_pub, "ros2": ros2_pub, "mpcc": mpcc_pub}

if __name__ == "__main__":
    role, transport, mode, rate = sys.argv[1:5]
    if role == "sub":
        SUBS[transport](mode, int(rate), sys.argv[5], opts(sys.argv[6:]))
    else:
        PUBS[transport](mode, int(rate), opts(sys.argv[5:]))
