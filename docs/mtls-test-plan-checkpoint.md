# mTLS reference test checkpoint — 2026-11-26

Implementation source: https://github.com/IbrahimHilali/physical-protocols/blob/main/tests/test_mtls_integration.py

Five integration scenarios were committed for the Python TLS 1.3/TCP reference endpoint. Disposable OpenSSL test certificates cover: authorized peer, wrong server hostname, untrusted server CA, untrusted client certificate, and CA-trusted but unauthorized client. GitHub Actions Python job now explicitly checks OpenSSL availability and runs unittest discovery.

Three MPCC wire vectors were independently checked with Python struct packing and all matched. **Rust tests and mTLS integration tests have not been independently observed passing.** GitHub Actions results have not been verified.

This is **not QUIC**. Research R3 requires a maintained Rust QUIC implementation, authenticated peer binding, negative handshake tests, bounded resources, key lifecycle and reconnection semantics before it can be marked complete. Real robot safety remains out of scope.
