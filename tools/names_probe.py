import struct,sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=open('work/source/disc/1ST_READ.BIN','rb').read()
i=0x11eea8;cs=[]
while d[i]:cs.append(d[i:i+2].decode('cp932','replace'));i+=2
open('work/source/charset.txt','w',encoding='utf-8').write(''.join(cs))
print(len(cs),''.join(cs[:256]))
def nm(b):return ''.join(cs[c] for c in b if c)
if __name__=='__main__':
    print(d[0x126f00:0x127100].hex())
