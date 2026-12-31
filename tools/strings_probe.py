import struct,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
d=open('work/source/disc/1ST_READ.BIN','rb').read(); B=0x8c010000
# every aligned dword that looks like a pointer into image
refs=collections.defaultdict(list)
for i in range(0,len(d)-3,4):
    v=struct.unpack_from('<I',d,i)[0]
    if B<=v<B+len(d): refs[v-B].append(i)
def cstr(o):
    e=d.find(b'\0',o); return d[o:e]
def jp(b):
    try:t=b.decode('cp932')
    except: return None
    if any(ord(c)<32 and c not in '\r\n' for c in t):return None
    return t if any('\u3041'<=c<='\u30fe' or '\u4e00'<=c<='\u9fff' or '\uff01'<=c<='\uff5e' or '\u3000'<=c<='\u303f' for c in t) else None
S={}
for o in refs:
    if o and d[o-1]!=0 and o%4: continue
    t=jp(cstr(o))
    if t: S[o]=t
print('pointed JP strings',len(S),'unique',len(set(S.values())),'chars uniq',sum(map(len,set(S.values()))))
# all NUL-terminated strings in the text area
A={};o=0x11f000
while o<0x1c9000:
    if d[o]==0:o+=1;continue
    b=cstr(o);t=jp(b)
    if t and len(t)>1:A[o]=t
    o+=len(b)+1
print('all',len(A),'unique',len(set(A.values())),'chars',sum(map(len,set(A.values()))))
un=[o for o in A if o not in S]
print('unpointed',len(un),'unique unpointed',len({A[o] for o in un}-set(S.values())))
for o in un[:400:7]:print('%x'%o,repr(A[o][:80]))
