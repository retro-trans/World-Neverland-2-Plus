"""Map of a screen as the game draws it: every label picture and text line of one frame with id, position and size.
uimap.py SESSION NAME [UPDATE DRAW PAGE]   -> work/ui/NAME.png (screenshot with numbered boxes) and work/ui/NAME.json
Without UPDATE DRAW the screen that is open now is mapped.  Sprite numbers are those of labels.tsv and sprites.py."""
import sys,os,re,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import dbg,dc,glyphs,labels,screen,vwf
from PIL import Image,ImageDraw
SPRITE,TEXT=0x8c12c91c,0x8c014548
def english():
    e=json.load(open('work/translation/en/strings.json',encoding='utf-8'));v=json.load(open('work/translation/en/overrides.json',encoding='utf-8'));m={}
    for r in json.load(open('work/source/strings.json',encoding='utf-8')):
        for a in r['at']:m[int(a,16)+0x8c010000]=(a,v.get(a) or e.get(r['id'],''))
    return m
def trace(g,limit=700):
    g.cmd('clear');g.cmd('break 0x%x; break 0x%x'%(SPRITE,TEXT));out=[];M=english();start=None
    for _ in range(limit):
        r=g.cmd('adv 60; reg pc; reg r4; reg r5; reg r6; reg pr')
        if 'stop breakpoint' not in r:break
        pc,a,b,c,pr=[int(x,16) for x in re.findall(r'ok 0x([0-9a-f]+)',r)[-5:]]
        s=lambda v:v-(1<<32) if v>>31 else v
        if pc==TEXT:
            t=M.get(c)
            if not t:
                d=b''.join(w.to_bytes(4,'little') for w in g.r32(c&~3,12))[c&3:].split(b'\0')[0];t=(None,re.sub('[^\x20-\x7e]','',d.decode('latin1')))
            rec=dict(kind='text',id=t[0],text=re.sub('&[0-9]','',t[1]),x=s(a),y=s(b),caller='%x'%pr)
        else:rec=dict(kind='sprite',id=a+1,x=s(b),y=s(c),caller='%x'%pr)
        key=(rec['kind'],rec['id'],rec['x'],rec['y'],rec['caller'])
        if start is None:start=key
        elif key==start and len(out)>3:break          # the next frame begins
        out.append(rec)
    g.cmd('clear');return out
def main(name,title,*scr):
    g=dbg.Game(name)
    if scr:
        screen.show(name,int(scr[0],16),int(scr[1],16),20)
        if len(scr)>2:g.cmd('w32 0x8c347070 %d; adv 20'%int(scr[2]))
    n=re.search(r'shot (\d+)\.png',g.cmd('adv 2; shot')).group(1);rec=trace(g);lab={}
    for l in open('work/translation/en/labels.tsv',encoding='utf-8'):
        f=l.rstrip('\n').split('\t')
        if f[0].isdigit():lab[int(f[0])]=(f[2],f[1])
    im=Image.open(os.path.join(dc.HOME,name,n+'.png')).convert('RGB').resize((640,480),0);big=im.resize((1280,960),0);d=ImageDraw.Draw(big);seen=set();out=[]
    for r in rec:
        if r['kind']=='sprite':
            try:q=glyphs.rec(r['id']);r['w'],r['h']=q[2],q[3]
            except Exception:continue
            if r['id'] in lab:
                r['text'],k=lab[r['id']]
                if k=='chip':r['w']=labels.tag(r['text']).shape[1]+4
        else:
            try:r['w']=vwf.width(r['text'].split('&a')[0])
            except KeyError:r['w']=0
            r['h']=14
            if not r['text'].strip():continue
        k=(r['kind'],r['id'],r['x'],r['y'])
        if k in seen:continue
        seen.add(k);out.append(r)
    for i,r in enumerate(out):
        r['no']=i
        if r['kind']=='sprite' and 'text' not in r:continue
        c=(0,90,255) if r['kind']=='text' else (230,0,90);x,y=r['x']*4,r['y']*4
        d.rectangle((x,y,x+r['w']*4,y+r['h']*4),outline=c);d.text((x+2,y-11),str(i),fill=c,stroke_width=1,stroke_fill='white')
    os.makedirs('work/ui',exist_ok=True);big.save('work/ui/%s.png'%title)
    json.dump(dict(screen=title,update=scr[0] if scr else None,draw=scr[1] if scr else None,units='game pixels, 320x240',items=out),open('work/ui/%s.json'%title,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(title,len(out),'items',sum(r['kind']=='text' for r in out),'texts')
if __name__=='__main__':main(*sys.argv[1:])
