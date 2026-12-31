"""Merge work/translation/en/batches/*.tsv into strings.json and validate.   merge.py [-v] [ID-from ID-to]"""
import json,re,glob,os,sys
from collections import Counter
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import vwf
# $endN$ (sentence endings), $me1$, $you1$ carry no information in English and may be dropped
CODE=re.compile(r'%\d?\$?[-0-9]*[sdc]|&\d|\$(?!end\d|me1|you1)[A-Za-z0-9_]+\$')
def norm(t):return re.sub(r'%\d\$','%',t)
def px(s):
    s=re.sub(r'%\d\$','%',s);s=re.sub(r'\$[A-Za-z0-9_]+\$','',s)
    return [sum(12 if '\u3000'<=c or ord(c)>127 else (vwf.adv(c) if c!='&' else 12) for c in re.sub('%s','',re.sub(r'&\d','',l))) for l in s.split('&a')]
def lines(s,w,jp=False):
    s=re.sub(r'%\d\$','%',s);s=re.sub(r'\$[A-Za-z0-9_]+\$','',s).replace('%s','XXXXXX' if not jp else '\u3042'*4);n=0
    if jp:
        for l in re.sub(r'&\d','',s).split('&a'):n+=max(1,-(-sum(12 if ord(c)>127 else 6 for c in l)//w))
        return n
    return len(vwf.wrap(s.replace('&&','+'),w))
def load():
    en={}
    for f in sorted(glob.glob('work/translation/en/batches/*.tsv')):
        for n,l in enumerate(open(f,encoding='utf-8'),1):
            l=l.rstrip('\n')
            if not l:continue
            i,t=l.split('\t',1)
            if i in en:print('DUP',f,n,i)
            en[i]=t
    return en
def speech():
    import speech as sp
    D=open('work/source/disc/1ST_READ.BIN','rb').read();rows=sp.rows(D);en={}
    for l in open('work/translation/en/speech.tsv',encoding='utf-8'):
        i,t=l.rstrip('\n').split('\t',1);en[int(i)]=t
    bad=[]
    for i,t in rows:
        if not t:continue
        if i not in en:bad.append((i,'SPEECH MISSING',''.join(t)));continue
        f=lambda x:Counter(c for c in CODE.findall(x) if c[0]!='&')
        a,b=f(''.join(t)),f(en[i])
        if a!=b:bad.append((i,'SPEECH TOKENS',en[i]))
        if len(vwf.wrap(re.sub(r'\$[A-Za-z0-9_]+\$','XXXXXXXXXX',en[i]),168))>3:bad.append((i,'SPEECH LINES',en[i]))
    return bad,sp.covered(D),len([1 for i,t in rows if t]),len(en)
def main():
    R=json.load(open('work/source/strings.json',encoding='utf-8'));J={r['id']:r['jp'] for r in R};en=load();bad=[]
    ids=[r['id'] for r in R];pos={k:n for n,k in enumerate(ids)}
    def near(i):      # widest original among the neighbouring list entries
        n=pos[i];return max(max(px(J[k])) for k in ids[max(0,n-5):n+6] if len(J[k])<=18 and '&a' not in J[k])
    for i,t in en.items():
        if i not in J:bad.append((i,'UNKNOWN ID',t));continue
        j=J[i]
        try:
            a=Counter(x for x in CODE.findall(norm(j)) if x[0]!='&');b=Counter(x for x in CODE.findall(norm(t)) if x[0]!='&')
            if a!=b:bad.append((i,'TOKENS',str(a-b)+str(b-a)))
            ca=[x for x in re.findall(r'&\d',j)];cb=re.findall(r'&\d',t)
            if Counter(ca)!=Counter(cb):bad.append((i,'COLOURS',j[:40]+' | '+t[:40]))
            if '&a' in j or len(j)>18:
                m=max(lines(j,168,True),1);n=lines(t,168)
                if n>m:bad.append((i,'LINES %d>%d'%(n,m),t))
            elif max(px(t))>near(i)+6:bad.append((i,'WIDTH %d>%d'%(max(px(t)),near(i)),j+' | '+t))
        except KeyError as e:bad.append((i,'GLYPH',str(e)+t))
    json.dump({k:en[k] for k in sorted(en)},open('work/translation/en/strings.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    r=[int(x,16) for x in sys.argv[1:] if re.fullmatch('[0-9a-f]{5,6}',x)]
    show=[b for b in bad if not r or r[0]<=int(b[0],16)<=r[1]]
    for b in show[:400]:print(*b)
    sb,cov,n,m=speech();print('speech rows %d/%d'%(m,n),*sb,sep='\n' if sb else ' ')
    c=Counter(b[1].split()[0] for b in bad);todo=[r['id'] for r in R if r['id'] not in en and r['id'] not in cov]
    print('translated %d + %d via speech table, open %d, of %d'%(len(en),len([1 for r in R if r['id'] in cov and r['id'] not in en]),len(todo),len(R)),dict(c),'open:',' '.join(todo))
if __name__=='__main__':main()
