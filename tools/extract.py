"""Extract every Japanese string of 1ST_READ.BIN -> work/source/strings.json (local only).
Unique text is one record; 'at' lists every file offset where it occurs."""
import json,sys,re,collections
sys.stdout.reconfigure(encoding='utf-8')
D=open('work/source/disc/1ST_READ.BIN','rb').read()
RANGES=[(0x11fd00,0x120560),(0x12f880,0x13f7a0),(0x13f7c0,0x13ff78),(0x142e00,0x1c8480),(0x125f90,0x127030),(0x12f7e8,0x12f880)]      # manual index and housing messages last: earlier ids stay the first occurrence
SKIP=[];EXTRA=(0x142edc,0x14302c,0x1c5954,0x1bc002)
JP=re.compile('[\u3041-\u30fe\u4e00-\u9fff\u3000-\u303f\uff01-\uff5e]')
def good(s):
    try:t=s.decode('cp932')
    except UnicodeDecodeError:return None
    if not JP.search(t) or re.search('[\x00-\x09\x0b-\x1f\x7f-\x9f\ue000-\uf8ff\uff61-\uff9f]',t):return None
    return t
def scan():
    import struct
    global SKIP
    SKIP=[]
    ptr={v-0x8c010000 for v in struct.unpack('<%dI'%(len(D)//4),D[:len(D)//4*4]) if 0x8c010000<=v<0x8c010000+len(D)}
    out=[]
    for a,b in RANGES:
        o=a
        while o<b:
            if D[o]==0:o+=1;continue
            e=D.index(b'\0',o);t=good(D[o:e])
            # a string packed right behind a pointer table starts after the pointer's 0x8c byte
            k=max([p for p in range(o+1,e) if p in ptr and D[p-1]==0x8c and good(D[p:e])],default=None)
            if k is None and not t:
                c=[p for p in range((o+4)&~3,e,4) if D[p-1]==0x8c and good(D[p:e])]
                k=c[-1] if c else None
            if k is not None and (not t or D[k-1]==0x8c and (D[o:o+1]==b'\x8c' or k%4==0)):o=k;t=good(D[o:e])
            for q in EXTRA:
                if o<q<e:o=q;t=good(D[o:e])
            if t:out.append((o,t))
            elif re.search(rb'[\x81-\x9f\xe0-\xea][\x40-\xfc]',D[o:e]):SKIP.append((o,D[o:e]))
            o=e+1
    return out
if __name__=='__main__':
    r=scan();g=collections.OrderedDict()
    for o,t in r:g.setdefault(t,[]).append(o)
    json.dump([{'id':'%06x'%v[0],'jp':k,'at':['%06x'%x for x in v]} for k,v in g.items()],open('work/source/strings.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(len(r),'occurrences',len(g),'unique',sum(len(t) for t in g),'chars')
    print('skipped',len(SKIP));
    json.dump([['%06x'%o,s.hex()] for o,s in SKIP],open('work/source/skipped.json','w'))
    c=collections.Counter(o>>12 for o,s in SKIP);print({hex(k<<12):v for k,v in sorted(c.items())})
