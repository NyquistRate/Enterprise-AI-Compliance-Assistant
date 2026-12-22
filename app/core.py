import os, re, sqlite3, hashlib, hmac, secrets, time
from pathlib import Path
import jwt
ROOT = Path(os.getenv('DATA_DIR','data'))
ROOT.mkdir(parents=True,exist_ok=True)
SECRET = os.getenv('JWT_SECRET') or secrets.token_hex(32)
def db():
    c=sqlite3.connect(ROOT/'app.db'); c.row_factory=sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS users (name TEXT PRIMARY KEY, salt TEXT, digest TEXT, role TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS audit (ts INTEGER, actor TEXT, action TEXT, detail TEXT)')
    return c
def digest(password,salt):
    return hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
def create_user(name,password,role):
    if role not in ('admin','analyst','viewer') or len(password)<12: raise ValueError('Invalid role or password shorter than 12 characters')
    salt=secrets.token_hex(16)
    with db() as c: c.execute('INSERT INTO users VALUES (?,?,?,?)',(name,salt,digest(password,salt),role))
def login(name,password):
    with db() as c: row=c.execute('SELECT * FROM users WHERE name=?',(name,)).fetchone()
    if not row or not hmac.compare_digest(row['digest'],digest(password,row['salt'])): return None
    return jwt.encode({'sub':name,'exp':int(time.time())+3600},SECRET,algorithm='HS256')
def identity(token):
    name=jwt.decode(token,SECRET,algorithms=['HS256'],options={'require':['exp','sub']})['sub']
    with db() as c: row=c.execute('SELECT name,role FROM users WHERE name=?',(name,)).fetchone()
    if not row: raise ValueError('Unknown user')
    return dict(row)
def audit(actor,action,detail=''):
    with db() as c: c.execute('INSERT INTO audit VALUES (?,?,?,?)',(int(time.time()),actor,action,detail))
def chunks(text,size=180,overlap=30):
    words=text.split()
    if not 0<=overlap<size: raise ValueError('Invalid overlap')
    for start in range(0,len(words),size-overlap):
        yield ' '.join(words[start:start+size])
        if start+size>=len(words): break
def tokens(s): return re.findall(r'\w+',s.lower())
def fuse(*rankings):
    scores={}
    for ranking in rankings:
        for i,key in enumerate(ranking): scores[key]=scores.get(key,0)+1/(60+i+1)
    return sorted(scores,key=scores.get,reverse=True)
