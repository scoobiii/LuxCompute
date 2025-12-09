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
