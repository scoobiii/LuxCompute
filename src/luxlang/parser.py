"""parser.py
A tiny parser that understands examples like:
  emit source:850nm -> mzi:1 | shift phase:+90deg -> detect out:0
and produces a structured AST.
"""
from typing import List, Dict, Any, Tuple
import re
from .lexer import lex

# AST node helpers

def parse_number_unit(token: str) -> Tuple[float, str]:
    # returns (value, unit) e.g. '850nm' -> (850.0,'nm')
    m = re.match(r"(\d+(?:\.\d+)?)(nm|deg)?", token)
    if not m:
        raise ValueError(f"Invalid number/unit: {token}")
    val = float(m.group(1))
    unit = m.group(2) or ''
    return val, unit


def split_pipeline(tokens: List[Tuple[str,str]]) -> List[List[Tuple[str,str]]]:
    # Split tokens by PIPE into pipeline segments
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
    # find EMIT at start
    if len(tokens) == 0:
        return {}
    # tokens are tuples
    # we accept patterns: IDENT COLON NUMBER_UNIT ARROW IDENT COLON NUMBER_UNIT (PIPE ...)? ARROW DETECT IDENT COLON NUMBER
    try:
        segs = split_pipeline(tokens)
    except Exception as e:
        raise
    # basic structure
    ast = {'emit': None, 'pipeline': [], 'detect': None}
    # parse first segment: emit ... -> device
    # find 'ARROW' position
    tokvals = tokens
    # parse emit source:N
    # find 'IDENT COLON NUMBER_UNIT' sequence at start
    if tokens[0][0] == 'IDENT' and tokens[0][1].lower() == 'emit':
        # consume 'emit'
        rest = tokens[1:]
        # expect IDENT COLON NUMBER_UNIT
        if len(rest) >= 3 and rest[0][0] == 'IDENT' and rest[1][0] == 'COLON' and rest[2][0] == 'NUMBER_UNIT':
            src_name = rest[0][1]
            val, unit = parse_number_unit(rest[2][1])
            ast['emit'] = {'name': src_name, 'value': val, 'unit': unit}
            # find ARROW to device
            # search index of ARROW after position 2
            idx_arrow = None
            for i,(k,v) in enumerate(rest[3:], start=3):
                if k == 'ARROW':
                    idx_arrow = i
                    break
            if idx_arrow is None:
                return ast
            # device token after arrow: IDENT COLON NUMBER_UNIT or IDENT COLON IDENT
            if len(rest) > idx_arrow+2 and rest[idx_arrow+1][0] == 'IDENT' and rest[idx_arrow+2][0] in ('NUMBER_UNIT','IDENT'):
                dev = {'type': rest[idx_arrow+1][1], 'id': rest[idx_arrow+2][1]}
                ast['pipeline'].append(dev)
            # handle pipeline modifiers by splitting by PIPE and handling following segments
            segs = split_pipeline(rest[idx_arrow+1:])
            # segs[0] contains device; subsequent segments contain modifiers
            for seg in segs[1:]:
                # look for SHIFT PHASE:+90deg or IDENT phase:+90deg patterns
                s = tokens_to_str(seg)
                if 'shift' in s.lower():
                    # extract number_unit
                    m = re.search(r"(\+?\-?\d+(?:\.\d+)?(?:deg)?)", s)
                    if m:
                        val, unit = parse_number_unit(m.group(1))
                        ast['pipeline'].append({'type':'phase_shift','value':val,'unit':unit})
                elif 'detect' in s.lower() or 'detect' in tokens_to_str(seg).lower():
                    # detect out:0
                    m = re.search(r"out:\s*(\d+)", s)
                    if m:
                        ast['detect'] = int(m.group(1))
                else:
                    # unknown modifier: attempt generic parse
                    pass
    return ast

if __name__ == '__main__':
    import sys, json
    if len(sys.argv) < 2:
        print('Usage: parser.py "<line>"')
        sys.exit(1)
    ast = parse_emit_statement(' '.join(sys.argv[1:]))
    print(json.dumps(ast, indent=2))
