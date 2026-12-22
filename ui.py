import os,requests,streamlit as st
st.set_page_config(page_title='Compliance AI',layout='wide'); st.title('Enterprise Compliance & Risk Assistant')
base=os.getenv('API_URL','http://localhost:8000')
def call(method,path,**kwargs):
    try:
        r=requests.request(method,base+path,headers={'Authorization':'Bearer '+st.session_state.get('token','')},timeout=180,**kwargs); r.raise_for_status(); return r.json()
    except requests.RequestException as e: st.error(str(e)); return None
if not st.session_state.get('token'):
    with st.form('login'):
        name=st.text_input('Username'); pw=st.text_input('Password',type='password')
        if st.form_submit_button('Sign in'):
            r=call('POST','/login',json={'username':name,'password':pw})
            if r: st.session_state.token=r['access_token']; st.rerun()
    st.stop()
if st.sidebar.button('Sign out'): st.session_state.clear(); st.rerun()
st.caption('Decision support only. Citation identifiers are checked, not legal accuracy or entailment.')
a,b,c=st.tabs(['Ask / assess risk','Upload policy (admin)','Audit (admin)'])
with a:
    q=st.text_area('Question',placeholder='What controls are required for privileged access?')
    if st.button('Analyze') and q:
        with st.spinner('Retrieving evidence...'): r=call('POST','/ask',json={'question':q})
        if r:
            st.write(r['answer']); st.caption(f"Mode: {r['mode']} | Citation IDs valid: {r['verified']}")
            for i,e in enumerate(r['evidence'],1):
                with st.expander(f"[{i}] {e['source']} · page {e['page']}"): st.write(e['text'])
with b:
    f=st.file_uploader('Policy',type=['pdf','txt','md'])
    if f and st.button('Index document'):
        r=call('POST','/documents',files={'file':(f.name,f.getvalue())});
        if r: st.success(f"Indexed {r['chunks']} chunks")
with c:
    if st.button('Load audit events'):
        r=call('GET','/audit');
        if r is not None: st.dataframe(r)
