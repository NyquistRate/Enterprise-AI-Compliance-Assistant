import io
from fastapi import FastAPI,Depends,HTTPException,UploadFile,File
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,Field
from pypdf import PdfReader
from app.core import login,identity,audit,db
from app.retrieval import ingest
from app.agent import graph
app=FastAPI(title='Compliance AI'); bearer=HTTPBearer()
def user(auth:HTTPAuthorizationCredentials=Depends(bearer)):
    try: return identity(auth.credentials)
    except Exception: raise HTTPException(401,'Invalid or expired token')
class Login(BaseModel):
    username:str
    password:str
class Question(BaseModel):
    question:str=Field(min_length=3,max_length=4000)
@app.get('/health')
def health(): return {'status':'ok'}
@app.post('/login')
def sign_in(body:Login):
    token=login(body.username,body.password)
    if not token: raise HTTPException(401,'Invalid credentials')
    return {'access_token':token}
@app.post('/documents')
def upload(file:UploadFile=File(...),u=Depends(user)):
    if u['role']!='admin': raise HTTPException(403,'Admin required')
    data=file.file.read(10*1024*1024+1)
    if len(data)>10*1024*1024: raise HTTPException(413,'File too large')
    name=file.filename or 'document'
    try:
        if name.lower().endswith('.pdf'): pages=[(i+1,p.extract_text() or '') for i,p in enumerate(PdfReader(io.BytesIO(data)).pages)]
        elif name.lower().endswith(('.txt','.md')): pages=[(1,data.decode('utf-8'))]
        else: raise ValueError('Only PDF, TXT, MD supported')
        count=ingest(name,pages)
    except ValueError as e: raise HTTPException(400,str(e))
    audit(u['name'],'upload',name); return {'chunks':count}
@app.post('/ask')
def ask(body:Question,u=Depends(user)):
    if u['role']=='viewer': raise HTTPException(403,'Analyst or admin required')
    result=graph.invoke({'question':body.question}); audit(u['name'],'ask',result['mode']); return result
@app.get('/audit')
def logs(u=Depends(user)):
    if u['role']!='admin': raise HTTPException(403,'Admin required')
    with db() as c: return [dict(r) for r in c.execute('SELECT * FROM audit ORDER BY ts DESC LIMIT 100')]
