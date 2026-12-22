import os, uuid
from functools import lru_cache
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer, CrossEncoder
from rank_bm25 import BM25Okapi
from app.core import ROOT,chunks,tokens,fuse
COL='policies'
@lru_cache
def encoder(): return SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
@lru_cache
def reranker(): return CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
@lru_cache
def client():
    url=os.getenv('QDRANT_URL'); c=QdrantClient(url=url,api_key=os.getenv('QDRANT_API_KEY')) if url else QdrantClient(path=str(ROOT/'vectors'))
    if not c.collection_exists(COL): c.create_collection(COL,vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE))
    return c
def ingest(name,pages):
    rows=[{'source':name,'page':page,'text':chunk} for page,text in pages for chunk in chunks(text)]
    if not rows: raise ValueError('No extractable text')
    vectors=encoder().encode([r['text'] for r in rows],normalize_embeddings=True)
    points=[models.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL,f'{name}:{i}:{r["text"]}')),vector=v.tolist(),payload=r) for i,(r,v) in enumerate(zip(rows,vectors))]
    client().upsert(COL,points=points,wait=True); return len(points)
def retrieve(query,k=5):
    c=client(); rows=[]; offset=None
    while True:
        batch,offset=c.scroll(COL,limit=256,offset=offset,with_payload=True); rows.extend(batch)
        if offset is None: break
    if not rows: return []
    lookup={str(r.id):r.payload for r in rows}
    bm=BM25Okapi([tokens(r.payload['text']) for r in rows]); scores=bm.get_scores(tokens(query))
    sparse=[str(rows[i].id) for i in sorted(range(len(rows)),key=lambda i:scores[i],reverse=True)[:20]]
    dense=[str(p.id) for p in c.query_points(COL,query=encoder().encode(query,normalize_embeddings=True).tolist(),limit=20).points]
    candidates=[lookup[i] for i in fuse(dense,sparse)[:20]]
    ranks=reranker().predict([(query,r['text']) for r in candidates]); return [dict(r,score=float(s)) for r,s in sorted(zip(candidates,ranks),key=lambda x:x[1],reverse=True)[:k]]
