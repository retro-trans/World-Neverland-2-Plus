"""Text checks over all strings and pages.  qa.py numbers|terms|negation|words|style"""
import json,sys,re,os,glob,collections
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import review
S={k:re.sub(r'\$\w+\$','',review.f(review.jp(v))) for k,v in ((r['id'],r['jp']) for r in json.load(open('work/source/strings.json',encoding='utf-8')))};E={k:review.f(v) for k,v in review.e.items()}
P={}
for f in glob.glob('work/translation/en/pages/*.txt'):
    n=0
    for l in open(f,encoding='utf-8'):
        if l.startswith('=='):n=l.split()[1]
        P.setdefault(os.path.basename(f)[:-4]+' '+str(n),[]).append(re.sub(r'\{[^}]*\}|^#.*|^@[\d ]+','',l.strip()))
P={k:' '.join(v) for k,v in P.items()}
W='zero one two three four five six seven eight nine ten eleven twelve'.split()
def numbers():
    n=0
    for k,j in S.items():
        if k not in E:continue
        a=re.findall(r'\d+',j.translate(str.maketrans('０１２３４５６７８９','0123456789')));e=E[k].lower();b=re.findall(r'\d+',e)
        bad=[x for x in a if x not in b and not(int(x)<13 and W[int(x)] in e) and not(x=='1' and re.search(r'\b(a|an|once|first|every|each|this|another|single|per|top|only)\b',e)) and not(x=='2' and re.search('twice|second|both|twin|pair|couple',e)) and not(x=='3' and 'third' in e) and not(x=='10' and 'tenth' in e) and not(x=='100' and 'hundred' in e)]
        if bad:n+=1;print(k,bad,j[:80],'=',E[k][:120])
    print('number mismatches',n)
def terms():
    g=json.load(open('work/glossary/glossary.json',encoding='utf-8'));T={}
    for sec,v in g.items():
        if isinstance(v,dict):
            for a,b in v.items():
                if isinstance(b,str) and len(a)>=2 and re.search('[ぁ-ヶ一-龥]',a):T[a]=b
    n=0;c=collections.Counter();norm=lambda t:re.sub(r'[^a-z0-9 ]','',t.lower())
    for k,j in S.items():
        if k not in E:continue
        for a,b in T.items():
            if a in j and not any(a!=x and a in x and x in j for x in T):
                w=[x for x in re.split(r'[ /]',norm(re.sub(r'\(.*?\)','',b))) if len(x)>2 and x not in('the','and')]
                if w and not all(x[:max(4,len(x)-2)] in norm(E[k]) for x in w):
                    c[a]+=1
                    if c[a]<=3:n+=1;print(k,a,'->',b,'|',j[:60],'=',E[k][:90])
    print(len(T),'terms; most missed',c.most_common(40))
def negation():
    n=0
    for k,j in S.items():
        if k not in E or not re.search('ない|ません|ぬ[。！]|ず、|なし',j):continue
        if not re.search(r"\b(not|no|never|nothing|nobody|none|without|cannot|neither|nor|un\w+|only|fail\w*|except|hardly|few|little|un|in\w+able|must|need|have to|should|had better|lack\w*|cancel\w*|refuse\w*|instead|why|let's|before|else|until|if|too|may|might|please|could|would|will you|won|want|sorry|missing|lonely|sure|don|doesn|didn|isn|can|aren|wasn|haven|couldn|shouldn|ain)\b|n't",E[k],re.I):n+=1;print(k,j[:90],'=',E[k][:140])
    print('to check',n)
def words():
    c=collections.Counter();w={}
    for k,t in list(E.items())+list(P.items()):
        for x in re.findall(r"[A-Za-z][a-z']+",re.sub(r'\$\w+\$|%\w','',t)):c[x.lower()]+=1;w.setdefault(x.lower(),k)
    r=[x for x in c if c[x]==1 and len(x)>4];print(len(c),'different words,',len(r),'once');print(' '.join(sorted(r)))
def style():
    for k,t in list(E.items())+list(P.items()):
        for p,m in((r'\b(\w+) \1\b','doubled word'),(r' ,| \.(?!\.)|,,|;;','space before mark'),(r'\ba [aeio]\w','a/an'),(r'\ban [bcdfgjklmnpqrstvwxz]\w','an/a'),(r'\bi\b','small i'),(r'[a-z]\.[A-Z]','no space'),(r'\b(teh|recieve|seperate|occured|definately|untill|wich|alot)\b','spelling'),(r'\b(anymore|colour|favour|honour|grey|centre|defence|theatre|cancelled)\b','UK/US')):
            for q in re.finditer(p,t):
                if q.group(0).lower() not in('had had','that that','bye bye'):print(k,m,repr(t[max(0,q.start()-25):q.end()+25]))
if __name__=='__main__':globals()[sys.argv[1]]()
