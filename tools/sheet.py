"""Contact sheet: sheet.py OUT.png COLS SCALE file..."""
import sys
from PIL import Image,ImageDraw
def sheet(files,cols,scale=1,labels=True):
    ims=[Image.open(f).convert('RGBA') for f in files]
    w=int(max(i.width for i in ims)*scale);h=int(max(i.height for i in ims)*scale)
    S=Image.new('RGB',(cols*(w+4),-(-len(ims)//cols)*(h+14)),(60,0,90));dr=ImageDraw.Draw(S)
    for k,i in enumerate(ims):
        x,y=k%cols*(w+4),k//cols*(h+14)
        j=i.resize((int(i.width*scale),int(i.height*scale)));S.paste(j,(x,y+11),j)
        if labels:dr.text((x,y),files[k].split('/')[-1].split('\\')[-1][:-4],fill='white')
    return S
if __name__=='__main__':sheet(sys.argv[4:],int(sys.argv[2]),float(sys.argv[3])).save(sys.argv[1])
