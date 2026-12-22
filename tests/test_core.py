from app.core import chunks,fuse,tokens

def test_chunks(): assert list(chunks('a b c d e',3,1))==['a b c','c d e']
def test_fuse(): assert fuse(['a','b'],['b','c'])[0]=='b'
def test_tokens(): assert tokens('Hello, WORLD!')==['hello','world']
