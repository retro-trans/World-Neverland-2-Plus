"""Look for Japanese text in the program outside the areas read by extract.py (Shift-JIS, and the game's own one-byte code).
usage: scan.py [MIN]    MIN = shortest run reported (default 3 characters)"""
import sys,os,re
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import extract,build
def runs(d,lo):
    i=0
    while i<len(d)-1:
        j=i;s='';kana=0
        while j<len(d)-1:
            c=d[j]
            if 0x81<=c<=0x9f or 0xe0<=c<=0xea:
                t=d[j+1]
                if not(0x40<=t<=0xfc and t!=0x7f):break
                try:ch=d[j:j+2].decode('cp932')
                except UnicodeDecodeError:break
                kana+='\u3041'<=ch<='\u30fe';s+=ch;j+=2
            elif 0x20<=c<0x7f and s:s+=chr(c);j+=1
            else:break
        n=sum(ord(c)>0x3000 for c in s)
        if n>=lo and kana*3>=n and (j>=len(d) or d[j] in(0,10,13)):yield i,s;i=j
        else:i+=1
def known(o):
    return any(a<=o<b for a,b in extract.RANGES) or any(a<=o<a+6*n for a,n in(build.FAMILY,build.GIVEN)) or build.CHARSET-0x10<=o<build.CHARSET+0x1000
if __name__=='__main__':
    lo=int(sys.argv[1]) if len(sys.argv)>1 else 3;d=open(build.SRC+'1ST_READ.BIN','rb').read()
    f=[(o,s) for o,s in runs(d,lo) if not known(o)]
    print('Shift-JIS runs outside the extracted areas:',len(f))
    for o,s in f:print('%06x %s'%(o,s[:70]))
