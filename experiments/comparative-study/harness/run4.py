"""Phase 4 (PROTOCOL.md): native-message baseline on Zenoh and MQTT.

Usage: python3 run4.py OUT_DIR [reps] [rates...]
"""
import os
import random
import subprocess
import sys
import time

from run import run_one

CONFIGS = [("C1-Zenoh", "zenoh", "raw"), ("N-Zenoh", "zenoh", "native"), ("C2-Zenoh", "zenoh", "msp"),
           ("C1-MQTT", "mqtt", "raw"), ("N-MQTT", "mqtt", "native"), ("C2-MQTT", "mqtt", "msp")]


def main():
    out_dir = sys.argv[1]
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    rates = [int(r) for r in sys.argv[3:]] or [1000, 5000]
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20261130)
    port = 9100
    for rep in range(1, reps + 1):
        for rate in rates:
            order = CONFIGS[:]
            rng.shuffle(order)
            for name, transport, mode in order:
                out = os.path.join(out_dir, f"{name}__{rate}__r{rep}.json")
                port += 1
                t0 = time.monotonic()
                for attempt in (1, 2):
                    try:
                        run_one(transport, mode, rate, out, port)
                    except subprocess.TimeoutExpired:
                        pass
                    if os.path.exists(out):
                        break
                    with open(os.path.join(out_dir, "failures.log"), "a") as f:
                        f.write(f"{name} {rate} r{rep} attempt {attempt}: no result\n")
                    port += 1
                print(f"r{rep} {rate:>5}/s {name:<9} {time.monotonic() - t0:5.1f}s "
                      f"{'ok' if os.path.exists(out) else 'FAILED'}", flush=True)


if __name__ == "__main__":
    main()
