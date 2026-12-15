"""Load the original functions without starting the Pygame event loop."""
import ast
import queue
from pathlib import Path
from types import SimpleNamespace

def test_path():
    tree = ast.parse(Path(__file__).with_name('Mars_Escape.py').read_bytes())
    namespace = {'q':queue, 'BlockSize':10}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name in ('get_path', 'get_adjacent'):
            exec(compile(ast.Module([node], []), 'Mars_Escape.py', 'exec'), namespace)
    class Block:
        def __init__(self, x, y):
            self.pos = SimpleNamespace(center=(x,y), centerx=x, centery=y)
    a,b,c,other = blocks = [Block(0,0), Block(10,0), Block(20,0), Block(40,10)]
    for block in blocks:
        namespace['get_adjacent'](block, blocks)
    assert b.adj == [a,c]
    path = namespace['get_path']
    assert path(a,c) == [b,c,c]
    assert path(a,a) == [a]
    assert path(a,other) == []
