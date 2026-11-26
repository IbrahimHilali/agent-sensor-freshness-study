# Implementation handoff: MSP v0.3

Target: **physical MSP implementation repository (unverified; do not guess).**

1. Inventory existing Rust/Python modules, transport layers, schemas, tests and CI.
2. Record current passing/failing tests and source commit before modifications.
3. Add ADR-0002 link and update implementation spec without breaking current wire compatibility.
4. Introduce versioned observation envelope, explicit clock domain/uncertainty and schema negotiation behind feature flags.
5. Implement bounded queue/backpressure with drop accounting; add overload and reconnect tests.
6. Verify Rust/Python interoperability against golden fixtures.
7. Implement authenticated QUIC sessions and per-stream capabilities, with replay and unauthorized-access tests.
8. Add raw/event/hybrid modes with measurable loss and task-quality metrics.
9. Add ROS 2 interoperability as an MRP bridge, not an LLM control bypass.
10. Run reproducible baseline comparisons; publish artifacts and limitations.

Do not mark these tasks implemented until verified in the physical repository.
