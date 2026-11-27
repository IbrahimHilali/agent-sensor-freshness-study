"""Phase 5 (PROTOCOL.md): payload control, session replication, durable receiver.

Usage: python3 run5.py OUT_DIR SESSION [reps]
Results: OUT_DIR/s<SESSION>/<config>__<rate>__r<rep>.json
"""
import os
import random
import subprocess
import sys
import time

from run import run_one

CORE = [(f"{k}-{st}", st.lower(), mode) for st in ("Zenoh", "MQTT")
        for k, mode in (("C1", "raw"), ("C1J", "json"), ("N", "native"), ("C2", "msp"))]
DURABLE = [("D-Zenoh", "zenoh", "durable")]


def main():
    out_dir = os.path.join(sys.argv[1], f"s{sys.argv[2]}")
    session = int(sys.argv[2])
    reps = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20261131 + session)
    port = 9300 + 200 * session
    plan = [(1000, CORE), (5000, CORE)] + ([(100, DURABLE), (1000, DURABLE)] if session == 1 else [])
    for rep in range(1, reps + 1):
        for rate, configs in plan:
            order = configs[:]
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
                print(f"s{session} r{rep} {rate:>5}/s {name:<9} {time.monotonic() - t0:5.1f}s "
                      f"{'ok' if os.path.exists(out) else 'FAILED'}", flush=True)


if __name__ == "__main__":
    main()
