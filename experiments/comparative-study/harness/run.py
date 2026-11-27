"""Run the pre-registered matrix: configurations x rates x repetitions, interleaved.

Usage: python3 run.py OUT_DIR [reps] [rates...]
Each run starts fresh processes (and a fresh Mosquitto broker or ROS 2 container).
Results: OUT_DIR/<config>__<rate>__r<rep>.json ; failures are logged to OUT_DIR/failures.log.
"""
import os
import random
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PP_SRC = os.environ.get("PP_SRC", "/home/user/physical-protocols/src")
ENV = dict(os.environ, PYTHONPATH=PP_SRC)
PY = sys.executable

CONFIGS = [
    ("C1-MQTT", "mqtt", "raw"), ("C2-MQTT", "mqtt", "msp"),
    ("C1-Zenoh", "zenoh", "raw"), ("C2-Zenoh", "zenoh", "msp"),
    ("C1-ROS2", "ros2", "raw"), ("C2-ROS2", "ros2", "msp"),
    ("C1-MCPpush", "mcp-push", "raw"), ("C2-MCPpush", "mcp-push", "msp"),
    ("C1-MCPpull", "mcp-pull", "raw"), ("C2-MCPpull", "mcp-pull", "msp"),
    ("C3-MPCC", "mpcc", "msp"),
]


def wait_file(path, timeout=15):
    t0 = time.monotonic()
    while not os.path.exists(path) and time.monotonic() - t0 < timeout:
        time.sleep(0.05)


def run_one(transport, mode, rate, out, port):
    tmp = tempfile.mkdtemp()
    if transport == "ros2":
        subprocess.run([os.path.join(HERE, "ros2run.sh"), mode, str(rate), os.path.dirname(out),
                        os.path.basename(out), PP_SRC], timeout=180, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return
    if transport.startswith("mcp"):
        subprocess.run([PY, os.path.join(HERE, "mcp_bench.py"), "client", transport[4:], mode,
                        str(rate), out], env=ENV, timeout=180, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return
    broker = None
    if transport == "mqtt":
        conf = os.path.join(tmp, "mq.conf")
        with open(conf, "w") as f:
            f.write(f"listener {port} 127.0.0.1\nallow_anonymous true\nmax_queued_messages 1000\n"
                    "max_inflight_messages 1000\npersistence false\n")
        broker = subprocess.Popen(["mosquitto", "-c", conf], stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
        time.sleep(0.5)
    ready = os.path.join(tmp, "ready")
    sub = subprocess.Popen([PY, os.path.join(HERE, "pubsub.py"), "sub", transport, mode, str(rate),
                            out, f"port={port}", f"ready={ready}"], env=ENV,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wait_file(ready)
    try:
        subprocess.run([PY, os.path.join(HERE, "pubsub.py"), "pub", transport, mode, str(rate),
                        f"port={port}"], env=ENV, timeout=120, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sub.wait(timeout=60)
    finally:
        for p in (sub, broker):
            if p and p.poll() is None:
                p.kill()


def main():
    out_dir = sys.argv[1]
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    rates = [int(r) for r in sys.argv[3:]] or [100, 1000, 5000]
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20261127)
    port = 7700
    for rep in range(1, reps + 1):
        for rate in rates:
            order = CONFIGS[:]
            rng.shuffle(order)
            for name, transport, mode in order:
                out = os.path.join(out_dir, f"{name}__{rate}__r{rep}.json")
                if os.path.exists(out):
                    continue
                port += 1
                t0 = time.monotonic()
                for attempt in (1, 2):   # pre-registered: re-run once only on crash / no result
                    try:
                        run_one(transport, mode, rate, out, port)
                    except subprocess.TimeoutExpired:
                        pass
                    if os.path.exists(out):
                        break
                    with open(os.path.join(out_dir, "failures.log"), "a") as f:
                        f.write(f"{name} {rate} r{rep} attempt {attempt}: no result\n")
                    port += 1
                print(f"r{rep} {rate:>5}/s {name:<11} {time.monotonic() - t0:5.1f}s "
                      f"{'ok' if os.path.exists(out) else 'FAILED'}", flush=True)


if __name__ == "__main__":
    main()
