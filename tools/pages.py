"""Contact sheets of the image pages.  pages.py FILE.DAT FIRST COUNT COLS SCALE OUT.png"""
import sys;sys.path.insert(0,'tools')
from tim import find,image
from PIL import Image,ImageDraw
def load(n):
    d=open('work/source/disc/PLUTODC/'+n,'rb').read();return d,list(find(d))
if __name__=='__main__':
    n,a,c,cols,sc,out=sys.argv[1:];a,c,cols=int(a),int(c),int(cols);sc=float(sc)
    d,T=load(n);sel=range(a,min(a+c,len(T)));w,h=image(d,T[a]).size;W,H=int(w*sc),int(h*sc)
    S=Image.new('RGB',(cols*(W+4),(len(sel)+cols-1)//cols*(H+14)),(40,0,60));dr=ImageDraw.Draw(S)
    for k,i in enumerate(sel):
        im=image(d,T[i]).convert('RGBA');bg=Image.new('RGBA',im.size,(255,247,214,255));bg.alpha_composite(im)
        x,y=k%cols*(W+4),k//cols*(H+14);S.paste(bg.convert('RGB').resize((W,H),0 if sc==int(sc) else 1),(x,y+12));dr.text((x,y),'%s %d'%(n,i),fill='yellow')
    S.save(out);print(len(T),w,h)
