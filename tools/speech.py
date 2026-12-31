"""Speech table of 1ST_READ.BIN: rows of 5 string pointers at 0x1bf7d4 joined at run time.   speech.py -> work/source/dump/speech.txt"""
import struct
B=0x8c010000;BASE=0x1bf7d4;END=0x1c1944;OUT='work/source/dump/speech.txt'
def rows(D):
    r=[]
    for i in range((END-BASE)//20):
        p=struct.unpack_from('<5I',D,BASE+20*i);t=[]
        for v in p:
            if v:
                o=v-B;t.append(D[o:D.index(b'\0',o)].decode('cp932'))
        r.append((i,t))
    return r
def covered(D):
    # ids of unique strings whose every occurrence is reached only through this table
    import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    import extract
    n=BASE,END;ptr=set(struct.unpack_from('<%dI'%((END-BASE)//4),D,BASE));other=set(struct.unpack_from('<%dI'%(BASE//4),D,0))|set(struct.unpack_from('<%dI'%((len(D)-END)//4),D,END))
    first={};ok={}
    for o,t in extract.scan():
        k='%06x'%first.setdefault(t,o);ok[k]=ok.get(k,True) and (o+B in ptr and o+B not in other)
    return {k for k,v in ok.items() if v}
if __name__=='__main__':
    D=open('work/source/disc/1ST_READ.BIN','rb').read()
    with open(OUT,'w',encoding='utf-8') as f:
        for i,t in rows(D):f.write('%d\t%s\n'%(i,'|'.join(t)))
