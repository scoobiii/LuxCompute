"""translator.py
Translate LuxLang AST including split/merge to LuxIL JSON
"""
import json
from src.luxlang import parser as pl

def translate_line(line: str):
    ast = pl.parse_emit_statement(line)
    if not ast or ast.get('emit') is None:
        return None
    components = []
    em = ast['emit']
    components.append({
        'type':'emitter',
        'name':em['name'],
        'params':{'lambda':em['value'],'phase':0.0,'amplitude':1.0}
    })
    for dev in ast.get('pipeline', []):
        if dev.get('type','').lower()=='phase_shift':
            components.append({'type':'phase_shift','value':dev.get('value')})
        else:
            components.append({'type':dev.get('type'),'id':dev.get('id')})
    for s in ast.get('split', []):
        components.append({'type':'split','config':s})
    for m in ast.get('merge', []):
        components.append({'type':'merge','config':m})
    if ast.get('detect') is not None:
        components.append({'type':'detect','out':ast.get('detect')})
    return {'meta':{'format':'LuxIL','version':'0.4'}, 'components':components}

if __name__ == '__main__':
    import sys
    if len(sys.argv)<2:
        print('Usage: translator.py file.lux')
        sys.exit(1)
    line = open(sys.argv[1]).read().strip()
    print(json.dumps(translate_line(line), indent=2))
