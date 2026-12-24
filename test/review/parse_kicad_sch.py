import re, sys, json

def tokenize(text):
    # strip newlines outside strings? keep simple: replace newlines with space
    return re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^()\s]+', text)

def parse(tokens):
    pos = 0
    def parse_sexp():
        nonlocal pos
        t = tokens[pos]
        if t == '(':
            pos += 1
            items = []
            while tokens[pos] != ')':
                items.append(parse_sexp())
            pos += 1
            return items
        else:
            pos += 1
            if t.startswith('"') and t.endswith('"'):
                return t[1:-1]
            return t
    out = []
    while pos < len(tokens):
        out.append(parse_sexp())
    return out

def find(node, key):
    """yield direct children lists whose car == key"""
    if isinstance(node, list):
        if node and node[0] == key:
            yield node
        for c in node:
            yield from find(c, key)

def attr(node, name):
    for c in node:
        if isinstance(c, list) and c and c[0] == name:
            return c[1:] if len(c) > 2 else c[1]
    return None

def libid_of(sym):
    a = attr(sym, 'lib_id')
    return a[0] if a else None

def props_of(sym):
    d = {}
    for c in sym:
        if isinstance(c, list) and c and c[0] == 'property':
            d[c[1]] = c[2] if len(c) > 2 else ''
    return d

def path_of(sym):
    p = attr(sym, 'at')
    return p

def main(fn):
    text = open(fn).read()
    tree = parse(tokenize(text))
    root = tree[0]
    # symbols
    syms = []
    for s in find(root, 'symbol'):
        lid = libid_of(s)
        if lid is None:
            continue
        pr = props_of(s)
        syms.append({'lib_id': lid, 'ref': pr.get('Reference',''), 'value': pr.get('Value',''), 'footprint': pr.get('Footprint',''), 'dnp': pr.get('DNP','')})
    print("== SYMBOLS:", fn)
    seen=set()
    for s in syms:
        k=(s['lib_id'], s['ref'])
        print(f"{s['ref']:8s} | {s['value'][:40]:40s} | {s['lib_id']}")
    # sheets
    print("== SHEETS:")
    for sh in find(root,'sheet'):
        inst = attr(sh,'instances')
        proj = None
        for i in find(sh,'project'):
            proj = i
        print(' ', [x for x in sh if not isinstance(x,list)][:1], end=' ')
        for p in find(sh,'property'):
            if p[1] in ('Sheetname','Sheetfile'):
                print(p[1]+'='+str(p[2]), end='; ')
        print()
if __name__=='__main__':
    main(sys.argv[1])
