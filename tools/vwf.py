"""Font metrics + rendering simulator. Uses the same glyph art and advance widths the build inserts.
usage: vwf.py OUT.png WIDTH LINES SCALE "text" ["text"...]"""
import json,os,sys
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__))
FONT=json.load(open(os.path.join(HERE,'font','font.json'),encoding='utf-8'))
SPACE=4
def adv(c):
    if c==' ':return SPACE
    if c in FONT:return len(FONT[c][0])+1
    if ord(c)<128:raise KeyError(c)
    return 12
def width(s):return sum(map(adv,s))
def tokens(s):
    i=0
    while i<len(s):
        if s[i]=='&' and i+1<len(s) and (s[i+1].isdigit() or s[i+1]=='a'):yield s[i:i+2];i+=2
        else:yield s[i];i+=1
def wrap(s,w):
    """same greedy algorithm as the in-game hook; returns list of lines (lists of (colour,char))"""
    out=[[]];x=0;last=-1;wl=0;col='1'
    T=list(tokens(s));end=max([i for i,t in enumerate(T) if len(t)==1 or t=='&a'],default=-1)
    for i,t in enumerate(T):
        if t=='&a':out.append([]);x=0;last=-1;continue
        if len(t)==2:col=t[1];continue
        a=adv(t);x+=a;out[-1].append((col,t))
        if t==' ':last=len(out[-1])-1;wl=0
        else:wl+=a
        if x>w or x==w and i<end:     # a full line breaks by itself in the game; a newline after it would leave an empty line
            if last>=0:
                ln=out[-1];out[-1]=ln[:last];out.append(ln[last+1:]);x=wl;last=-1
            else:
                k=out[-1].pop();out.append([k]);x=a
    return out
PAL={'0':(90,90,90),'1':(110,110,110),'2':(30,90,200),'3':(230,80,20),'4':(200,40,120),'5':(0,140,90),'6':(120,60,200),'7':(200,160,0),'8':(60,60,60),'9':(255,255,255)}
def cell(c):
    """12x12 cell with 0 empty,1 face,2 shadow"""
    m=[[0]*13 for _ in range(12)]
    for y,r in enumerate(FONT[c]):
        for x,p in enumerate(r):
            if p=='#':
                m[y+1][x]=1
    for y in range(11,-1,-1):
        for x in range(11,-1,-1):
            if m[y][x]==0 and ((x and m[y][x-1]==1) or (y and m[y-1][x]==1) or (x and y and m[y-1][x-1]==1)):m[y][x]=2
    return [r[:12] for r in m]
def render(s,w,lines,bg=(255,247,214)):
    im=Image.new('RGB',(w,lines*14),bg);px=im.load()
    for k,l in enumerate(wrap(s,w)):
        x=0
        for col,c in l:
            if c in FONT:
                for yy,r in enumerate(cell(c)):
                    for xx,v in enumerate(r):
                        X,Y=x+xx,k*14+yy
                        if v and X<w and Y<lines*14 and xx<=adv(c):
                            if v==1:px[X,Y]=PAL[col]
                            elif px[X,Y]==bg:px[X,Y]=tuple((a+b)//2 for a,b in zip(PAL[col],bg)) if 0 else (205,198,175)
            x+=adv(c)
    return im
if __name__=='__main__':
    w,n,sc=map(int,sys.argv[2:5]);T=sys.argv[5:]
    S=Image.new('RGB',(w+8,(n*14+6)*len(T)),(120,80,40))
    for i,t in enumerate(T):S.paste(render(t,w,n),(4,i*(n*14+6)+3))
    S.resize((S.width*sc,S.height*sc),0).save(sys.argv[1])
    print([len(wrap(t,w)) for t in T],[width(t) for t in T])
