"""Read the Dreamcast high-density track (MODE1/2352): list and extract files.
usage: gdfs.py list | gdfs.py extract OUTDIR"""
import sys, os, struct, glob
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACK=glob.glob(os.path.join(glob.escape(ROOT),"*(Track 3).bin"))[0]
BASE=45000  # LBA of the first sector of track 3
class Track:
    def __init__(s,path=TRACK): s.f=open(path,"rb")
    def read(s,lba,size):
        n=(size+2047)//2048
        s.f.seek((lba-BASE)*2352); raw=s.f.read(n*2352)
        return b"".join(raw[i*2352+16:i*2352+2064] for i in range(n))[:size]
    def walk(s,lba=None,size=None,pre=""):
        if lba is None:
            p=s.read(BASE+16,2048); lba,=struct.unpack_from("<I",p,158); size,=struct.unpack_from("<I",p,166)
        d=s.read(lba,size); o=0
        while o<len(d):
            n=d[o]
            if n==0: o=(o//2048+1)*2048; continue
            l,=struct.unpack_from("<I",d,o+2); z,=struct.unpack_from("<I",d,o+10); fl=d[o+25]
            nm=d[o+33:o+33+d[o+32]]
            if nm not in(b"\0",b"\1"):
                nm=nm.decode("ascii").split(";")[0]
                if fl&2: yield from s.walk(l,z,pre+nm+"/")
                else: yield pre+nm,l,z
            o+=n
if __name__=="__main__":
    t=Track()
    for nm,l,z in sorted(t.walk(),key=lambda x:x[1]):
        print(l,z,nm)
        if sys.argv[1]=="extract":
            p=os.path.join(sys.argv[2],nm); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"wb").write(t.read(l,z))
