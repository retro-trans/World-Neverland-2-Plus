"""Translation debug tool (see docs/debug_tools.md).
  dbg.py find TEXT            which records hold this text (English or Japanese, spaces and line breaks ignored)
  dbg.py show ID              source, English, positions in the program, width of every line
  dbg.py say SESSION ID...    show records in the RUNNING game in its own message box, one screenshot each.
                              Uses the current translation files, so no rebuild is needed.  A quoted text works in place of an ID.
  dbg.py names SESSION        the message boxes that are open now (position, letters, flags)
SESSION is a dc.py session standing in the world (any scene that shows the status bar)."""
import sys,os,json,re,struct,tempfile
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import dc,vwf
HOOK=0x8c014548        # drawstr: the status bar calls it every frame from the main thread
BOX_NEW=0x8c014038     # (x,y,string) -> box that grows with its text, as the ceremonies, lessons and talks use it
BOX_FREE=0x8c0140d8    # (box)
BOXES,BOXSIZE,VISIBLE=0x8c25e6a4,0x410,0x40e
HEAPLIT=0x8c013920     # start of the heap; the gap below it is free
PAGES=int(os.environ.get('PAGES','1'))      # screenshots per message, 45 frames apart
SAMPLE=['Pat','Rose','12','3','Kork','Rim']
def load():
    s={r['id']:r for r in json.load(open('work/source/strings.json',encoding='utf-8'))}
    return s,json.load(open('work/translation/en/strings.json',encoding='utf-8'))
flat=lambda t:re.sub(r'&[0-9a]|\s|　','',t).lower()
def find(t):
    s,e=load();q=flat(t);n=0
    for k,r in s.items():
        if q in flat(r['jp']) or q in flat(e.get(k,'')):n+=1;print(k,'|',r['jp'][:60],'|',e.get(k,'(speech table)')[:90])
    import speech,build
    for i,l in enumerate(open('work/translation/en/speech.tsv',encoding='utf-8')):
        if q in flat(l.split('\t',1)[1]):n+=1;print('speech row',l.strip()[:120])
    for f in ('GUIDE','BEG','BOOK','KENPO','TOUR'):
        p=0
        for l in open('work/translation/en/pages/%s.txt'%f,encoding='utf-8'):
            if l.startswith('=='):p=l.split()[1]
            elif q in flat(re.sub(r'\{[^}]*\}','',l)):n+=1;print('page',f,p,'|',l.strip()[:100])
    print(n,'found')
def show(k):
    s,e=load();r=s[k];t=e.get(k,'');print('source ',r['jp']);print('English',t);print('at     ',' '.join('%08x'%(int(x,16)+0x8c010000) for x in r['at']))
    for l in re.sub(r'&[0-9]','',t).split('&a'):print('%4d px  %s'%(vwf.width(l),l))
class Game:
    def __init__(g,name):g.name=name
    def cmd(g,c):
        r=dc.send(g.name,c)
        if 'error' in r:raise SystemExit(r)
        return r
    def reg(g,r,v=None):return int(re.search(r'ok 0x([0-9a-f]+)',g.cmd('reg %s%s'%(r,'' if v is None else ' 0x%x'%v))).group(1),16)
    def r32(g,a,n=1):return [int(x,16) for x in g.cmd('r32 0x%x %d'%(a,n)).split('ok ')[1].split()]
    def halt(g):
        g.cmd('clear')
        if 'stop breakpoint' not in g.cmd('break 0x%x; adv 60'%HOOK):g.cmd('clear');raise SystemExit('the game draws no status bar here; load a state that stands in the world')
    def call(g,f,*a):
        """Run a game function between two frames, then put every register back."""
        g.halt();keep={r:g.reg(r) for r in ['r%d'%i for i in range(8)]+['pr']}
        for i,v in enumerate(a):g.reg('r%d'%(4+i),v)
        g.reg('pr',HOOK);g.reg('pc',f)
        if 'stop breakpoint' not in g.cmd('adv 60'):raise SystemExit('call did not return')
        out=g.reg('r0')
        for r,v in keep.items():g.reg(r,v)
        g.cmd('clear');return out
def say(name,items):
    import build
    g=Game(name);s,e=load();buf=(g.r32(HEAPLIT)[0]-0x1c0)&~3
    b=build.Build()
    for k in items:
        t=e.get(k,k);it=iter(SAMPLE*4);t=re.sub(r'%(\d\$)?s',lambda m:SAMPLE[int(m.group(1)[0])-1] if m.group(1) else next(it),t)
        d=b.enc(t)+b'\0'
        if len(d)>0x1b0:print('too long',k);continue
        f=os.path.join(tempfile.gettempdir(),'dbg_say.bin');open(f,'wb').write(d.ljust(len(d)+3&~3,b'\0'))
        g.cmd('poke 0x%x %s'%(buf,f.replace('\\','/')))
        box=g.call(BOX_NEW,76,78,buf)
        if not box:raise SystemExit('no free box')
        w=g.r32(box+VISIBLE&~3)[0];sh=8*(VISIBLE&3);g.cmd('w32 0x%x 0x%x'%(box+VISIBLE&~3,w&~(255<<sh)|1<<sh))
        
        for i in range(PAGES):print(k,g.cmd('adv 45; shot').strip().split('\n')[-1],g.r32(box,4),'%x'%g.r32(box+0x40c)[0])
        g.call(BOX_FREE,box);g.cmd('adv 4')
def names(name):
    g=Game(name)
    for i in range(16):
        a=BOXES+i*BOXSIZE;h=struct.unpack('<8h',struct.pack('<4I',*g.r32(a,4)))
        if h[0]>0:print('box',i,'x,y',h[0:2],'w,h',h[2:4],'letters',h[5])
if __name__=='__main__':
    a=sys.argv
    if len(a)<3:print(__doc__)
    else:{'find':lambda:find(a[2]),'show':lambda:show(a[2]),'say':lambda:say(a[2],a[3:]),'names':lambda:names(a[2])}[a[1]]()
