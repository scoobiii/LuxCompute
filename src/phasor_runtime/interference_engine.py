#!/usr/bin/env python3
# interference_engine.py — updated for pipeline devices
import math, json
from typing import Dict, Any

class Emitter:
    def __init__(self, name, lambda_nm, phase, amplitude):
        self.name = name
        self.lambda_nm = lambda_nm
        self.phase = phase
        self.amplitude = amplitude

def complex_from_amp_phase(a, phi):
    return a * complex(math.cos(math.radians(phi) if abs(phi)>6 else phi, math.sin(math.radians(phi) if abs(phi)>6 else phi)) )

def default_detector(c):
    return abs(c)**2

class LuxExecutor:
    def __init__(self, luxil):
        self.luxil = luxil
        self.emitters = {}
        self.outputs = {}

    def load(self):
        for c in self.luxil.get('components', []):
            if c.get('type') == 'emitter':
                p = c.get('params', {})
                self.emitters[c.get('name')] = Emitter(c.get('name'), p.get('lambda',850), p.get('phase',0.0), p.get('amplitude',1.0))

    def run(self):
        self.load()
        # process components sequentially: support mzi, phase_shift, detect
        # for simplicity, treat mzi as passthrough and phase_shift applies to all emitters
        for c in self.luxil.get('components', []):
            t = c.get('type')
            if t == 'phase_shift':
                v = c.get('value',0)
                # apply phase shift to all emitters
                for e in self.emitters.values():
                    e.phase += v
            elif t == 'mzi':
                # mzi id, ignore for now (placeholder)
                pass
            elif t == 'detect':
                out = c.get('out')
                # sum all emitter phasors
                s = 0+0j
                for e in self.emitters.values():
                    # e.phase is either radians or degrees — if value large assume degrees
                    phi = e.phase
                    try:
                        # if already numeric in radians
                        phir = float(phi)
                    except:
                        phir = 0.0
                    s += e.amplitude * complex(math.cos(phir), math.sin(phir))
                amp = abs(s)
                energy = amp**2
                self.outputs[f'out_{out}'] = {'amplitude': amp, 'phase': math.atan2(s.imag, s.real), 'energy': energy}
        return {'emitters': {k:vars(v) for k,v in self.emitters.items()}, 'outputs': self.outputs}

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print('Usage: interference_engine.py <luxil.json>')
        sys.exit(1)
    data = json.load(open(sys.argv[1]))
    ex = LuxExecutor(data if data.get('components') else data.get('luxil',data))
    print(json.dumps(ex.run(), indent=2))
