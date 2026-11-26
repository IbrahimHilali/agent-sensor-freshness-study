# MSP v0.1 experimental Python codec

This is a **local reference codec only**, not a network server or complete protocol. It implements the fixed 40-byte draft header and bounded payload parsing. It intentionally rejects flags and extensions; authentication, schema registry, discovery, streaming, QoS, and MRP are not implemented.

Requires Python 3.10+; no third-party dependencies.

```sh
PYTHONPATH=prototype python -m unittest discover -s prototype/tests -v
PYTHONPATH=prototype python prototype/bench_local.py
```

The microbenchmark measures only Python encoding/decoding overhead, not MCP/ROS 2/DDS/Zenoh/MQTT transport latency. No benchmark result is committed as evidence of real-world performance.

Security note: the codec is not safe to expose as an unauthenticated network service without a secure transport, session validation, and resource controls. Frame layout is exploratory and may change.
