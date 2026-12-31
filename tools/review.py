"""Side-by-side listing for text review.  review.py FIRST LAST [MINJP] [en]   (hex offsets)"""
import json,sys,re,os
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(os.path.dirname(HERE))
s=json.load(open('work/source/strings.json',encoding='utf-8'));e=json.load(open('work/translation/en/strings.json',encoding='utf-8'))
if isinstance(s,list):s={(r.get('id') or r.get('off')):(r.get('jp') or r.get('text')) for r in s}
def jp(v):return v if isinstance(v,str) else (v.get('jp') or v.get('text'))
f=lambda t:re.sub(r'&\d','',t).replace('&a','/').replace('\n','/').replace('　','')
if __name__=='__main__':
    a,b=int(sys.argv[1],16),int(sys.argv[2],16);m=int(sys.argv[3]) if len(sys.argv)>3 else 1;n=0;sp=''
    for k,v in s.items():
        if a<=int(k,16)<b and k in e:
            j=f(jp(v));t=f(e[k])
            if len(j)<m:continue
            h=t.split('/',1)
            print(k[1:] if len(k)==6 else k,j,'=',t)
