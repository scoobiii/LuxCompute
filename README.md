# LuxCompute — Photonic / Solar / Non-Thermal Compute (Full Project Tree)

## Sprint 2 (v0.2) — Interference Engine & Executor

This sprint adds:
- `src/phasor_runtime/interference_engine.py` — LuxIL executor & phasor solver
- `src/luxil/translator.py` — minimal LuxLang -> LuxIL translator
- `src/simulator/losses_model.py` — simple losses model
- `src/cli/luxc` and `src/cli/luxrun` — CLI wrappers
- `tests/test_interference.py` — simple pytest test

Run examples:
```bash
./scripts/run_examples.sh

## Sprint 2.1 (v0.3) — DSL parser & pipeline support

This patch: adds lexer & parser for pipeline DSL, updates translator and engine to support phase_shift and mzi placeholder, and fixes examples.

## Sprint 2.2 (v0.4) — Split/Merge support

This patch updates parser and translator to handle split/merge statements, updates engine to support amplitude splitting and merging, and bumps LuxIL version to 0.4.

## Sprint 2.2 (v0.4) — Split/Merge support

This patch updates parser and translator to handle split/merge statements, updates engine to support amplitude splitting and merging, and bumps LuxIL version to 0.4.
