# Model Sensor Protocol (MSP) — Research Repository

**Status:** research proposal and implementation-aligned architecture plan, **not** a validated performance or security claim. Updated 2026-11-26.

## Ecosystem
- **MPCC:** Rust-first minimal native binary communication core.
- **MSP:** sensor observations, timestamps, quality and bounded subscriptions.
- **MRP:** high-level robotics actions with independent physical safety controls.
- **Remote transport candidate:** authenticated QUIC/TLS 1.3; **local:** Unix domain sockets, optional carefully controlled shared memory.
- **Performance:** safe Rust baseline; SIMD intrinsics or selective assembly only when benchmarks justify it.
- **MCP:** outside the ecosystem; may be included only as a research comparator. ROS 2 adapter is optional.

## Read first
- [Architecture decision](docs/architecture-decision-2026-11-26.md)
- [Implementation-alignment specification](spec/IMPLEMENTATION_ALIGNMENT.md)
- [Revised roadmap](docs/roadmap.md)
- [Internal security review 2026-11-27](docs/security/internal-security-review-2026-11-27.md) and [external review scoping package](docs/security/external-review-scoping-package.md)
- [Native performance/security evaluation](experiments/native-optimization-plan.md)
- [Research paper](paper/MSP_research_paper.md); arXiv-ready preprint with first measurements: [paper/arxiv](paper/arxiv/msp-paper.pdf)
- [Original exploratory MSP1 sketch](spec/MSP_v0_1_draft.md) — **not the implemented MPCC wire format**
- [General benchmark plan](experiments/benchmark_plan.md)

**Implementation source:** https://github.com/IbrahimHilali/physical-protocols

## Research integrity
No comparative measurements or secure hardware operation have been validated. Do not claim superiority over ROS 2/DDS, Zenoh, MQTT or MCP without fair reproducible benchmarks.

## License

- **Code** (harnesses, analysis and figure scripts, prototype sketches): [Apache License 2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT), at your option.
- **Paper, documentation, specifications and data** (`paper/`, `docs/`, `spec/`, and the raw and analysed results under `experiments/`): [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE-CC-BY-4.0).

Copyright (c) 2026 Ibrahim Hilali.
