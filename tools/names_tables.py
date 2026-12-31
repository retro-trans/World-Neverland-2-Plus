"""The two name tables of 1ST_READ.BIN, in Japanese: {'family':[...],'given':[...]}"""
def read(f='work/source/disc/1ST_READ.BIN'):
    D=open(f,'rb').read();i=0x11eea8;cs=[]
    while D[i]:cs.append(D[i:i+2].decode('cp932','replace'));i+=2
    return {k:[''.join(cs[c] for c in D[a+6*i:a+6*i+6] if c) for i in range(n)] for k,a,n in(('family',0x127030,1000),('given',0x13ff78,2000))}
