"""lexer.py
Simple lexer for the Lux mini-DSL used in examples.
Recognizes tokens: EMIT, SOURCE, MZI, SHIFT, PHASE, DETECT, OUT, numbers with suffix nm/deg, identifiers, arrows, pipe.
"""
import re

TOKEN_SPEC = [
    ("ARROW", r"->"),
    ("PIPE", r"\|"),
    ("COLON", r":"),
    ("COMMA", r","),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("NUMBER_UNIT", r"\d+(?:\.\d+)?(?:nm|deg)?"),
    ("IDENT", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("WS", r"\s+"),
]

TOK_REGEX = re.compile("|".join(f"(?P<{n}>{p})" for n,p in TOKEN_SPEC))

class Token(NamedTuple := tuple):
    name: str
    value: str

def lex(text):
    pos = 0
    tokens = []
    for m in TOK_REGEX.finditer(text):
        kind = m.lastgroup
        value = m.group()
        if kind == 'WS':
            continue
        tokens.append((kind, value))
    return tokens

if __name__ == '__main__':
    import sys
    t = ' '.join(sys.argv[1:])
    print(lex(t))
