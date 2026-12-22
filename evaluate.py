from app.retrieval import retrieve
cases=[('How often is privileged access reviewed?','access_policy.txt'),('Who determines external incident notifications?','incident_policy.txt')]
hits=[]; rr=[]
for q,expected in cases:
    rows=retrieve(q); rank=next((i for i,r in enumerate(rows,1) if r['source']==expected),None); hits.append(bool(rank)); rr.append(1/rank if rank else 0); print(q,rank)
print({'hit_rate_at_5':sum(hits)/len(hits),'mrr_at_5':sum(rr)/len(rr),'n':len(cases)})
