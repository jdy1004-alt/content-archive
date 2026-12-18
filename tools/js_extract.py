"""Extract JS literals from a mini-app HTML file into Python objects using esprima.

The mini-apps keep their data inline in index.html / reports_data.js as JavaScript
object literals, which json cannot read. This walks the esprima AST instead.
"""
import json
import esprima


def find_literal_after(src, marker, open_ch='['):
    i = src.index(marker)
    j = src.index(open_ch, i)
    close_ch = {'[': ']', '{': '}'}[open_ch]
    depth = 0
    in_str = None
    k = j
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
        else:
            if c in '"\'`':
                in_str = c
            elif c == open_ch:
                depth += 1
            elif c == close_ch:
                depth -= 1
                if depth == 0:
                    return src[j:k + 1]
        k += 1
    raise ValueError('unbalanced literal after ' + marker)


def conv(node):
    t = node.type
    if t == 'ArrayExpression':
        return [conv(e) for e in node.elements]
    if t == 'ObjectExpression':
        d = {}
        for p in node.properties:
            if p.type != 'Property':
                continue
            k = p.key
            if k.type == 'Identifier':
                key = k.name
            elif k.type == 'Literal':
                key = str(k.value)
            else:
                key = None
            d[key] = conv(p.value)
        return d
    if t == 'Literal':
        return node.value
    if t == 'TemplateLiteral':
        return ''.join(q.value.cooked if q.value.cooked is not None else q.value.raw
                       for q in node.quasis)
    if t == 'UnaryExpression' and node.operator == '-':
        return -conv(node.argument)
    if t == 'BinaryExpression' and node.operator == '+':
        return conv(node.left) + conv(node.right)
    if t == 'Identifier':
        return {'__ident__': node.name}
    if t in ('NullLiteral', 'ThisExpression'):
        return None
    raise ValueError('unsupported node ' + t)


def load(src, marker, open_ch='['):
    txt = find_literal_after(src, marker, open_ch)
    ast = esprima.parseScript('(' + txt + ')')
    return conv(ast.body[0].expression)


if __name__ == '__main__':
    import sys
    data = load(open(sys.argv[1], encoding='utf-8').read(), sys.argv[2])
    print(json.dumps(data, ensure_ascii=False, indent=1))
