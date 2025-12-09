#!/usr/bin/env python3
# interference_engine.py — S2.2 engine update
import math, json
from typing import Dict, Any

class Emitter:
    def __init__(self, name, lambda_nm, phase, amplitude):
        self.name = name
        self.lambda_nm = lambda_nm
        self.phase = phase
        self.amplitude = amplitude

def complex_from_amp_phase(a, phi_deg):
    phi_rad = math.radians(phi_deg)
    return a * complex(math.cos(phi_rad), math.sin(phi_rad))

class LuxExecutor:
    def __init__(self, luxil):
        self.luxil = luxil
        self.emitters = {}
        self.outputs = {}

    def load(self):
        for c in self.luxil.get('components', []):
            if c.get('type')=='emitter':
                p=c.get('params',{})
                self.emitters[c.get('name')]=Emitter(c.get('name'), p.get('lambda',850), p.get('phase',0.0), p.get('amplitude',1.0))

    def run(self):
        self.load()
        for c in self.luxil.get('components', []):
            t=c.get('type')
            if t=='phase_shift':
                v=c.get('value',0)
                for e in self.emitters.values():
                    e.phase += v
            elif t=='mzi':
                pass
            elif t=='split':
                # placeholder: splits amplitude equally
                for e in self.emitters.values():
                    e.amplitude /= 2
            elif t=='merge':
                # placeholder: sums amplitudes
                total_amp=sum(e.amplitude for e in self.emitters.values())
                for e in self.emitters.values():
                    e.amplitude = total_amp
            elif t=='detect':
                out=c.get('out')
                s=0+0j
                for e in self.emitters.values():
                    s+=complex_from_amp_phase(e.amplitude,e.phase)
                amp=abs(s)
                energy=amp**2
                self.outputs[f'out_{out}']={'amplitude':amp,'phase':math.atan2(s.imag,s.real),'energy':energy}
        return {'emitters':{k:vars(v) for k,v in self.emitters.items()},'outputs':self.outputs}

if __name__=='__main__':
    import sys
    if len(sys.argv)<2:
        print('Usage: interference_engine.py <luxil.json>')
        sys.exit(1)
    data=json.load(open(sys.argv[1]))
    ex=LuxExecutor(data if data.get('components') else data.get('luxil',data))
    print(json.dumps(ex.run(),indent=2))
