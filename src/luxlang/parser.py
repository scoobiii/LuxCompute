"""parser.py
Updated parser to handle split/merge statements in addition to emit and pipeline.
"""
from typing import List, Dict, Any, Tuple
import re
from .lexer import lex

def parse_number_unit(token: str) -> Tuple[float, str]:
    m = re.match(r"(\d+(?:\.\d+)?)(nm|deg)?", token)
    if not m:
        raise ValueError(f"Invalid number/unit: {token}")
    val = float(m.group(1))
    unit = m.group(2) or ''
    return val, unit

def split_pipeline(tokens: List[Tuple[str,str]]) -> List[List[Tuple[str,str]]]:
    segs = []
    cur = []
    for k,v in tokens:
        if k == 'PIPE':
            segs.append(cur)
            cur = []
        else:
            cur.append((k,v))
    segs.append(cur)
    return segs

def tokens_to_str(tokens):
    return ' '.join(v for _,v in tokens)

def parse_emit_statement(line: str) -> Dict[str,Any]:
    tokens = lex(line)
    if not tokens:
        return {}
    ast = {'emit': None, 'pipeline': [], 'detect': None, 'split': [], 'merge': []}
    # Handle emit
    if tokens[0][0] == 'IDENT' and tokens[0][1].lower() == 'emit':
        rest = tokens[1:]
        if len(rest) >= 3 and rest[0][0]=='IDENT' and rest[1][0]=='COLON' and rest[2][0]=='NUMBER_UNIT':
            src_name = rest[0][1]
            val, unit = parse_number_unit(rest[2][1])
            ast['emit'] = {'name': src_name, 'value': val, 'unit': unit}
            # process pipeline after first ARROW
            idx_arrow = next((i for i,(k,v) in enumerate(rest) if k=='ARROW'), None)
            if idx_arrow is not None:
                pipeline_tokens = rest[idx_arrow+1:]
                segs = split_pipeline(pipeline_tokens)
                for seg in segs:
                    s = tokens_to_str(seg).lower()
                    if 'split' in s:
                        ast['split'].append(s)
                    elif 'merge' in s:
                        ast['merge'].append(s)
                    elif 'shift' in s:
                        m = re.search(r"(\+?\-?\d+(?:deg)?)", s)
                        if m:
                            val,_ = parse_number_unit(m.group(1))
                            ast['pipeline'].append({'type':'phase_shift','value':val})
                    elif 'detect' in s:
                        m = re.search(r"out:\s*(\d+)", s)
                        if m:
                            ast['detect'] = int(m.group(1))
                    else:
                        # generic device
                        if len(seg)>=2:
                            ast['pipeline'].append({'type':seg[0][1],'id':seg[1][1]})
    return ast

if __name__ == '__main__':
    import sys, json
    if len(sys.argv)<2:
        print('Usage: parser.py "<line>"')
        sys.exit(1)
    ast = parse_emit_statement(' '.join(sys.argv[1:]))
    print(json.dumps(ast, indent=2))
