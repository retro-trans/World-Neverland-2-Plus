"""Pair work/translation/en/names/{family,given}.txt with the tables in 1ST_READ.BIN -> names.json; report suspicious pairs."""
import json,sys,os,re
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import vwf
D=open('work/source/disc/1ST_READ.BIN','rb').read();i=0x11eea8;cs=[]
while D[i]:cs.append(D[i:i+2].decode('cp932','replace'));i+=2
K=dict(zip('アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワンガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポヴァィゥェォャュョッー★','- - - - - k k k k k s s s s s t t t t t n n n n n h h h h h m m m m m y y y r r r r r w n g g g g g z j z z z d j z d d b b b b b p p p p p v - - - - - y y y - - -'.split()))
C=dict(a='-',b='bv',c='kstg',d='dt',e='-',f='hv',g='gjkw',h='hk-',i='-',j='jyzhs',k='kg',l='r',m='mn',n='nm',o='-',p='pbh',q='k',r='rh',s='sz',t='t',u='-',v='bvhw',w='wv-b',x='sk',y='y-j',z='zstj')
def score(jp,en):      # consonant skeleton match, 0..1
    a=[K.get(c,'?') for c in jp];a=[x for x in a if x!='-'];b=[c for c in en.lower() if c.isalpha() and C[c]!='-']
    m=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for x in range(len(a)):
        for y in range(len(b)):m[x+1][y+1]=max(m[x][y+1],m[x+1][y],m[x][y]+(a[x] in C[b[y]]))
    return m[-1][-1]/max(1,len(a))
out={};bad=0
for f,a,n in(('family',0x127030,1000),('given',0x13ff78,2000)):
    J=[''.join(cs[c] for c in D[a+6*i:a+6*i+6] if c) for i in range(n)]
    E=[x.replace('_',' ') for x in open('work/translation/en/names/%s.txt'%f,encoding='utf-8').read().split()]
    print(f,len(J),len(E))
    run=0
    for k,(j,e) in enumerate(zip(J,E)):
        s=score(j,e);run=run+1 if s<.6 else 0
        if s<.6 and bad<60 or run==4:print(' ',k,j,e,'%.2f'%s);bad+=1
        w=sum(vwf.adv(c) if ord(c)<128 else 12 for c in e)
        if w>78:print('  wide',e,w)
        if j in out and out[j]!=e:e=out[j]
        out[j]=e
for l in open('work/translation/en/names/start.txt',encoding='utf-8'):      # residents of the ready-made worlds (INITDATA.BIN, DEMODATA.BIN)
    k,v=l.strip().split('=');out.setdefault(k,v)
old=json.load(open('work/translation/en/names.json',encoding='utf-8'))      # keep names added by hand; the lists above win
out={**old,**out}
json.dump(out,open('work/translation/en/names.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out),'names')
