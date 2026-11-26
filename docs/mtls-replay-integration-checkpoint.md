# MRP/TLS replay integration checkpoint

Implementation now includes real mTLS integration tests for certificate-bound command admission, authorization denial, expiry, replay denial and restart persistence. The Rust/Python differential CI job explicitly asserts Cargo availability.

A local reconstruction of the SQLite replay ledger passed checks for duplicate rejection, restart persistence, peer namespaces, capacity and expired-entry cleanup. **This does not verify the committed integration test or the full repository CI.** The available workflow-run lookup returned no PR-triggered runs and does not establish push CI results.

Remaining research acceptance gates: maintained Rust QUIC/TLS 1.3 implementation, actual cross-language CI evidence, peer certificate lifecycle, robust deadline/clock policy, distributed replay semantics, independent physical safety and hardware tests.
