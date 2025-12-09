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
