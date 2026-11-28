"""Phase 5: controlled A/B of SQLite synchronous=FULL vs EXTRA on the durable observation store.

Same code, same machine, alternating order; per run: 500 durable saves (one commit each) on a
fresh database in rollback-journal (DELETE) mode. Usage: PYTHONPATH=... python3 extra_ab.py OUT.json [runs]
"""
import json
import shutil
import statistics
import sys
import tempfile
import time

from physical_protocols.observation_store import ObservationStateStore
from physical_protocols.sensor_stream import StreamStatus

N = 500


def one(setting):
    tmp = tempfile.mkdtemp(dir="/home/user")   # real disk, not tmpfs
    st = ObservationStateStore(f"{tmp}/obs.db")
    st._db.execute(f"PRAGMA synchronous={setting}")
    assert st._db.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
    lat = []
    t0 = time.perf_counter()
    for i in range(1, N + 1):
        a = time.perf_counter_ns()
        st.save("bench", 1, StreamStatus(i, 0, i, 1000 + i))
        lat.append((time.perf_counter_ns() - a) / 1e3)
    total = time.perf_counter() - t0
    st.close()
    shutil.rmtree(tmp)
    lat.sort()
    return {"setting": setting, "p50_us": lat[N // 2], "p99_us": lat[int(0.99 * N) - 1], "per_s": N / total}


def main():
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    res = []
    for r in range(runs):
        for s in (("FULL", "EXTRA") if r % 2 == 0 else ("EXTRA", "FULL")):
            res.append(one(s))
    out = {"runs": res}
    for s in ("FULL", "EXTRA"):
        xs = [x for x in res if x["setting"] == s]
        out[s] = {k: statistics.median(x[k] for x in xs) for k in ("p50_us", "p99_us", "per_s")}
        out[s]["per_s_runs"] = [round(x["per_s"]) for x in xs]
    out["ratio_per_s_EXTRA_over_FULL"] = out["EXTRA"]["per_s"] / out["FULL"]["per_s"]
    out["ratio_p50_EXTRA_over_FULL"] = out["EXTRA"]["p50_us"] / out["FULL"]["p50_us"]
    with open(sys.argv[1], "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))


if __name__ == "__main__":
    main()
