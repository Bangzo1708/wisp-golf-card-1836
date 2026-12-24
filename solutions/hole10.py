import ast, operator as op, sys
# The calculator: safe + - * / evaluation.
OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
       ast.Div: op.truediv, ast.USub: op.neg}
def calc(n):
    if isinstance(n, ast.Expression): return calc(n.body)
    if isinstance(n, ast.Constant): return n.value
    if isinstance(n, ast.BinOp):
        return OPS[type(n.op)](calc(n.left), calc(n.right))
    return OPS[type(n.op)](calc(n.operand))
for line in sys.stdin:
    if line.strip():
        print(calc(ast.parse(line, mode="eval")))
