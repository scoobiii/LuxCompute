#!/usr/bin/env bash
# apply_sprint2.sh
# LuxCompute — Sprint 2 generator + git push
# Version: 0.2
# Date: 2025-12-09
set -euo pipefail

ROOT="$(pwd)"
echo ">>> Running apply_sprint2.sh in $ROOT"

# Ensure in repo root
if [ ! -d ".git" ]; then
  echo "Error: not in a git repo root. cd to the LuxCompute repository root and re-run."
  exit 1
fi

# Create directories if missing
mkdir -p src/phasor_runtime
mkdir -p src/simulator
mkdir -p src/luxil
mkdir -p src/cli
mkdir -p tests
mkdir -p docs
mkdir -p formal/lean4

###############################################
# 1) LuxIL schema (JSON)
###############################################
cat > src/luxil/schema.json <<'JSON'
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "LuxIL",
  "type": "object",
  "properties": {
    "meta": { "type": "object" },
    "components": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "type": { "type": "string" },
          "name": { "type": "string" },
          "params": { "type": "object" },
          "from": { "type": "string" },
          "to": { "type": "string" },
          "a": { "type": "string" },
          "b": { "type": "string" },
          "out": { "type": "string" }
        }
      }
    }
  },
  "required": ["meta", "components"]
}
JSON

###############################################
# 2) Interference Engine (Python)
###############################################
cat > src/phasor_runtime/interference_engine.py <<'PY'
#!/usr/bin/env python3
# interference_engine.py — LuxCompute Sprint2
import math, json
from typing import Dict, Any, NamedTuple

class Emitter(NamedTuple):
    name: str
    lambda_nm: float
    phase: float
    amplitude: float
    pol: float

def complex_from_amp_phase(amplitude: float, phase: float) -> complex:
    return amplitude * complex(math.cos(phase), math.sin(phase))

def default_detector(c: complex) -> float:
    return abs(c)**2

class LuxExecutor:
    def __init__(self, luxil: Dict[str, Any]):
        self.luxil = luxil
        self.emitters: Dict[str, Emitter] = {}
        self.outputs: Dict[str, Dict[str, Any]] = {}

    def load_emitters(self):
        for c in self.luxil.get("components", []):
            if c.get("type") == "emitter":
                p = c.get("params", {})
                self.emitters[c.get("name")] = Emitter(
                    name=c.get("name"),
                    lambda_nm=float(p.get("lambda_nm", p.get("lambda", 850.0))),
                    phase=float(p.get("phase", 0.0)),
                    amplitude=float(p.get("amplitude", 1.0)),
                    pol=float(p.get("pol", 0.0))
                )

    def run(self) -> Dict[str, Any]:
        self.load_emitters()
        for c in self.luxil.get("components", []):
            if c.get("type") == "interfere":
                a, b, out = c.get("a"), c.get("b"), c.get("out")
                ea, eb = self.emitters.get(a), self.emitters.get(b)
                if ea is None or eb is None:
                    self.outputs[out] = {"error": "missing emitter"}
                    continue
                ca = complex_from_amp_phase(ea.amplitude, ea.phase)
                cb = complex_from_amp_phase(eb.amplitude, eb.phase)
                cres = ca + cb
                amp = abs(cres)
                phase = math.atan2(cres.imag, cres.real)
                energy = amp**2
                self.outputs[out] = {
                    "complex": (cres.real, cres.imag),
                    "amplitude": amp,
                    "phase": phase,
                    "energy": energy,
                    "intensity": default_detector(cres)
                }
        return {"emitters": {k: e._asdict() for k, e in self.emitters.items()}, "outputs": self.outputs}

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: interference_engine.py <file.json>")
        sys.exit(1)
    with open(sys.argv[1]) as f:
        data = json.load(f)
    print(json.dumps(LuxExecutor(data).run(), indent=2))
PY
chmod +x src/phasor_runtime/interference_engine.py

###############################################
# 3) Losses model
###############################################
cat > src/simulator/losses_model.py <<'PY'
# Loss model — Sprint2

def apply_loss(amplitude: float, loss_db: float) -> float:
    return amplitude * (10 ** (-loss_db / 20.0))

def combine_crosstalk(amplitudes):
    n = len(amplitudes)
    factor = 1.0 - 0.01 * (n-1)
    return [a * factor for a in amplitudes]
PY

###############################################
# 4) Translator
###############################################
cat > src/luxil/translator.py <<'PY'
# Minimal LuxLang -> LuxIL translator
import json, re

def parse_simple_lux(path: str):
    comps = []
    for line in open(path):
        s = line.strip()
        if not s or s.startswith('#'): continue
        if s.upper().startswith('EMIT'):
            m = re.match(r"EMIT\\s+(\\w+)\\s*\\((.*)\\)", s)
            if m:
                name = m.group(1)
                params = {}
                for kv in m.group(2).split(','):
                    if '=' in kv:
                        k,v = kv.split('=',1)
                        try: params[k.strip()] = float(v)
                        except: params[k.strip()] = v
                comps.append({"type":"emitter","name":name,"params":params})
        if s.upper().startswith('INTERFERE'):
            parts = re.split(r"\\s+|,|->", s.replace('INTERFERE','').strip())
            t = [p for p in parts if p]
            if len(t)>=3:
                comps.append({"type":"interfere","a":t[0],"b":t[1],"out":t[2]})
    return {"meta":{"format":"LuxIL","version":"0.2"},"components":comps}

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 1:
        print("Usage: translator.py file.lux")
        sys.exit(1)
    print(json.dumps(parse_simple_lux(sys.argv[1]), indent=2))
PY
chmod +x src/luxil/translator.py

###############################################
# 5) CLI wrappers
###############################################
cat > src/cli/luxc <<'SH'
#!/usr/bin/env bash
python3 ../luxil/translator.py "$1"
SH
chmod +x src/cli/luxc

cat > src/cli/luxrun <<'SH'
#!/usr/bin/env bash
python3 ../phasor_runtime/interference_engine.py "$1"
SH
chmod +x src/cli/luxrun

###############################################
# 6) Tests
###############################################
cat > tests/test_interference.py <<'PYT'
from src.phasor_runtime.interference_engine import LuxExecutor

def test_simple_constructive():
    lux = {
      "meta":{"format":"LuxIL","version":"0.2"},
      "components":[
        {"type":"emitter","name":"S1","params":{"lambda":850,"phase":0.0,"amplitude":1.0}},
        {"type":"emitter","name":"S2","params":{"lambda":850,"phase":0.0,"amplitude":1.0}},
        {"type":"interfere","a":"S1","b":"S2","out":"OUT1"}
      ]
    }
    res = LuxExecutor(lux).run()
    assert abs(res["outputs"]["OUT1"]["amplitude"] - 2.0) < 1e-6
PYT

###############################################
# 7) Lean4 sketches
###############################################
cat > formal/lean4/interference.lean <<'LEAN'
namespace LuxCompute

structure Phasor where
  re : Float
  im : Float

def magnitude (p : Phasor) : Float := Float.sqrt (p.re*p.re + p.im*p.im)

def from_amp_phase (A phi : Float) : Phasor := ⟨A * Float.cos phi, A * Float.sin phi⟩

def add (p q : Phasor) : Phasor := ⟨p.re + q.re, p.im + q.im⟩

theorem add_magnitude_leq_sum (p q : Phasor) : magnitude (add p q) <= magnitude p + magnitude q := by
  admit

end LuxCompute
LEAN

###############################################
# Git commit & push
###############################################

git add .
git commit -m "[sprint2][v0.2] Sprint 2: interference engine, translator, losses, tests, lean sketches"
git push origin main

echo ">>> Sprint 2 completed and pushed."
