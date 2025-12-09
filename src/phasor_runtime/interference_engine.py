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
