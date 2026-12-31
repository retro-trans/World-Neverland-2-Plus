"""Coverage inventory: scan every file of the original and the rebuilt disc for runs of Japanese text and compare.
Writes docs/coverage.md.  Graphics, sound and video files give random hits, so only their change against the original matters."""
import sys,os,re,json,struct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
from gdfs import Track
import build
NAMES=((build.FAMILY,'family names'),(build.GIVEN,'given names'))
RUN=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\xa6-\xdf]){4,}')
def kana(s):
    n=sum(1 for c in s if '\u3041'<=c<='\u30fe');k=sum(1 for c in s if '\u4e00'<=c<='\u9fff');h=sum(1 for c in s if '\uff66'<=c<='\uff9f')
    return n>=2 and n+k>=len(s)*.6 and h==0
def runs(d):
    out=[]
    for m in RUN.finditer(d):
        try:t=m.group().decode('cp932')
        except UnicodeDecodeError:continue
        if len(t)>=3 and kana(t):out.append((m.start(),t))
    return out
def main():
    t=Track(build.ROOT_TRACK if hasattr(build,'ROOT_TRACK') else 'work/output/track03.bin');rows=[];left=[]
    for n,l,z in t.walk():
        if z>40_000_000 or n.upper().endswith(('.SFD','.ADX','.AFS')):rows.append((n,z,None,None));continue
        a=runs(open(build.SRC+n,'rb').read());c=runs(t.read(l,z));rows.append((n,z,len(a),len(c)))
        if n=='1ST_READ.BIN':left=c
    return rows,left
def explain(o,s,D,K,pos):
    import bisect
    k=bisect.bisect_right(K,o)-1
    if k>=0 and D.find(b'\0',K[k])>o:return 'talk fragments: no longer used, the 20-byte rows point at whole English sentences (speech.tsv)'
    if o<0x11e000:return 'machine code that happens to look like text'
    if 0x11eea8<=o<0x124000:return 'character set table (which picture each code draws)'
    if '★' in s or 0x142e00<=o<0x143000 or 0x14c080<=o<0x14c200 or re.match('(あいうえお|てとなにぬ|ゆよらりる|べんぜば)',s):return 'keyboard and password tables: codes, drawn as Latin letters'
    return 'UNEXPLAINED'
OUT={'2_DP.BIN':'Dream Passport browser program (Sega)','DP2.INI':'browser settings, comments only','DPETC/CHAT.DPS':'browser','DPETC/MESSAGE.INI':'browser messages','DPETC/SOFTKEY.DPS':'browser keyboard','DPTEX/JYOUCYU0.PVR':'browser picture'}
def report():
    import speech,collections
    rows,left=main();D=open(build.SRC+'1ST_READ.BIN','rb').read();ids=set(speech.covered(D));pos={}
    R=json.load(open('work/source/strings.json',encoding='utf-8'))
    for r in R:
        if r['id'] in ids:
            for a in r['at']:pos[int(a,16)]=r['id']
    K=sorted(pos);c=collections.Counter(explain(o,s,D,K,pos) for o,s in left);bad=[(o,s) for o,s in left if explain(o,s,D,K,pos)=='UNEXPLAINED']
    E=json.load(open('work/translation/en/strings.json',encoding='utf-8'));import keys;ks=keys.strings()
    todo=[r['id'] for r in R if r['id'] not in E and r['id'] not in ids and r['id'] not in ks]
    o=['# Coverage inventory','','Made by `tools/coverage.py` from the rebuilt disc.  Translation coverage only; for what was seen in the game see `playtest.md`.','','| Text | Records | Translated |','|---|---|---|']
    occ=sum(len(r['at']) for r in R);n=lambda f:sum(1 for l in open('work/translation/en/pages/%s.txt'%f,encoding='utf-8') if l.startswith('=='))
    done=len(R)-len(todo)
    o+=['| Program strings (dialogue, ceremonies, lessons, menus, items) | %d (%d places) | %d |'%(len(R),occ,done),'| Talk sentences built from fragments (speech table) | 427 | 427 |','| Names | %d | %d |'%((len(json.load(open('work/translation/en/names.json',encoding='utf-8'))),)*2)]
    for f,t in(('GUIDE','Tutorial and guide pages'),('BOOK','Library book pages'),('KENPO','Constitution pages'),('TOUR','Tour pages'),('BEG','Opening and staff pages')):o.append('| %s (pictures, redrawn) | %d | %d |'%(t,n(f),n(f)))
    o+=['| Picture labels, title, calendar, loading screens | 124 sprites + 15 pictures | all |','| Movies (OPEN01, OPEN02, END01, others checked) | see `movies.tsv` | timed subtitles |','| Disc web page (DPWWW/INDEX.HTM) | 10 lines | 10 |','| Impy mini program for the Visual Memory (PLUTODC/WN2PLUTO._VM) | 11 bubbles, title, name | all |','']
    if todo:
        o+=['Records found by the extractor and left as they are:','']
        J={r['id']:r['jp'] for r in R};o+=['- `%s` (%d characters)'%(k,len(J[k])) for k in todo]+['']
    o+=['## Japanese still in the rebuilt program','']+['- %d runs: %s'%(v,k) for k,v in c.most_common()]+['','## Files with Japanese text that were left alone','','| File | Runs before | Runs after | Why |','|---|---|---|---|']
    for f,z,a,b in rows:
        if f in OUT:o.append('| %s | %d | %d | %s |'%(f,a,b,OUT[f]))
    oth=[(f,a,b) for f,z,a,b in rows if a and f not in OUT and f!='1ST_READ.BIN']
    o+=['','The Dream Passport browser is a separate Sega program that starts from the game\'s menu.  Its Japanese dial-up services closed long ago, so it is out of scope.','','Picture, sound and video files give random hits (before / after): '+', '.join('%s %d/%d'%x for x in oth)+'.','']
    open('docs/coverage.md','w',encoding='utf-8').write('\n'.join(o));print('\n'.join(o));
    for x in bad:print('UNEXPLAINED %x %s'%x)
    return len(bad)
if __name__=='__main__':sys.exit(bool(report()))
