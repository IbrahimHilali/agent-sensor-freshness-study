# Local TLS smoke evidence

See [implementation verification record](https://github.com/IbrahimHilali/physical-protocols/blob/main/docs/verification-2026-11-26.md).

A local reconstruction of the Python reference passed five manually exercised certificate/capability scenarios: authorized peer accepted; unauthorized CA-trusted peer, untrusted client, incorrect server hostname and untrusted server CA rejected. An uncaught denial-handler exception was observed and a source fix pushed; the fix was not rerun locally. These results do **not** establish end-to-end repository CI, Rust interoperability, QUIC, or production security.
