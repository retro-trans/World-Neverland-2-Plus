import pickle,sys,collections
sys.path.insert(0,'tools');sys.stdout.reconfigure(encoding='utf-8')
from sh4 import D,B
calls,pool=pickle.load(open('work/source/xref.pickle','rb'))
def s(v):
    if not isinstance(v,int) or not 0x8c12e000<=v<B+len(D):return None
    b=D[v-B:].split(b'\0',1)[0] if False else D[v-B:v-B+400].split(b'\0')[0]
    try:t=b.decode('cp932')
    except:return None
    return t if len(b)>=2 and all(ord(c)>31 for c in t) else None
C=collections.Counter();ex={}
for t,l in calls.items():
    for site,r,st in l:
        for i,v in enumerate(r):
            q=s(v)
            if q and any(ord(c)>0x2000 for c in q):C[t,'r%d'%(i+4)]+=1;ex.setdefault((t,'r%d'%(i+4)),q)
        for k,v in st.items():
            q=s(v)
            if q and any(ord(c)>0x2000 for c in q):C[t,'sp']+=1;ex.setdefault((t,'sp'),q)
for (t,a),n in C.most_common():print(t if not isinstance(t,int) else '%x'%t,a,n,len(calls[t]),ex[t,a][:50])
