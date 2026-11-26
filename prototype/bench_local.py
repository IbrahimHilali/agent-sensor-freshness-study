"""Microbenchmark: local Python codec vs Python JSON/base64 framing.

NOT a benchmark of MCP, ROS 2, DDS, Zenoh or network transport.
Run: PYTHONPATH=prototype python prototype/bench_local.py
"""
import base64
import json
import statistics
import time
from msp.codec import Frame, encode, decode

def json_encode(f):
    return json.dumps({"stream_id": f.stream_id, "sequence": f.sequence,
        "capture_time_ns": f.capture_time_ns, "schema_id": f.schema_id,
        "payload_b64": base64.b64encode(f.payload).decode("ascii")},
        separators=(",", ":")).encode()

def json_decode(data):
    d = json.loads(data)
    return Frame(d["stream_id"], d["sequence"], d["capture_time_ns"],
                 d["schema_id"], base64.b64decode(d["payload_b64"]))

def bench(fn, n=10000):
    for _ in range(1000):
        fn()
    times = []
    for _ in range(7):
        t = time.perf_counter_ns()
        for _ in range(n):
            fn()
        times.append((time.perf_counter_ns() - t) / n)
    return statistics.median(times)

def main():
    print("Python in-process framing microbenchmark (ns/operation, median of 7)")
    for size in (32, 256, 4096, 65536):
        frame = Frame(1, 42, 123456, 7, bytes(size))
        binary = encode(frame)
        encoded_json = json_encode(frame)
        assert decode(binary) == json_decode(encoded_json) == frame
        for name, raw, enc, dec in (
            ("MSP-draft", binary, lambda: encode(frame), lambda: decode(binary)),
            ("JSON/base64", encoded_json, lambda: json_encode(frame), lambda: json_decode(encoded_json))
        ):
            print(f"payload={size} format={name} bytes={len(raw)} encode_ns={bench(enc):.0f} decode_ns={bench(dec):.0f}")
    print("No claims about end-to-end latency or other protocols can be inferred.")

if __name__ == "__main__":
    main()
