"""translator.py
Updated translator that consumes AST from parser and emits LuxIL JSON
"""
import json
from src.luxlang import parser as pl


def translate_line(line: str):
    ast = pl.parse_emit_statement(line)
    if not ast or ast.get('emit') is None:
        return None
    components = []
    # emitter
    em = ast['emit']
    if em['unit'] == 'nm' or em['unit'] == '':
        wavelength = em['value']
    else:
        wavelength = em['value']
    components.append({'type':'emitter','name':em['name'],'params':{'lambda':wavelength,'phase':0.0,'amplitude':1.0}})
    # pipeline devices
    for dev in ast.get('pipeline', []):
        if dev['type'].lower().startswith('mzi'):
            # device id may be '1' or like '1'
            components.append({'type':'mzi','id':str(dev.get('id'))})
        elif dev['type']=='phase_shift' or dev.get('type','').lower()=='phase_shift':
            components.append({'type':'phase_shift','value':dev.get('value')})
        else:
            # generic routing
            components.append({'type':dev.get('type'),'id':dev.get('id')})
    # detection
    if ast.get('detect') is not None:
        components.append({'type':'detect','out': ast.get('detect')})
    return {'meta':{'format':'LuxIL','version':'0.3'}, 'components':components}

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print('Usage: translator.py file.lux')
        sys.exit(1)
    line = open(sys.argv[1]).read().strip()
    print(json.dumps(translate_line(line), indent=2))
