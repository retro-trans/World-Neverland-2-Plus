"""MODE1/2352 sector encoder (EDC + ECC), numpy batch version."""
import numpy as np
_f=np.zeros(256,np.uint8);_b=np.zeros(256,np.uint8);_e=np.zeros(256,np.uint32)
for i in range(256):
    j=(i<<1)^(0x11d if i&0x80 else 0);_f[i]=j&255;_b[i^(j&255)]=i
    e=i
    for _ in range(8):e=(e>>1)^(0xD8018001 if e&1 else 0)
    _e[i]=e
def _ecc(s,maj,minr,mm,mi):
    # s: (n,2352) ; address bytes are included for mode 1
    size=maj*minr;src=s[:,12:12+2340 if False else 2352]
    a=np.zeros((len(s),maj),np.uint8);b=np.zeros((len(s),maj),np.uint8)
    idx=(np.arange(maj)>>1)*mm+(np.arange(maj)&1)
    for _ in range(minr):
        t=src[:,idx];a=_f[a^t];b=b^t
        idx=idx+mi;idx=np.where(idx>=size,idx-size,idx)
    a=_b[_f[a]^b];return a,a^b
def encode(lba,data):
    """data: bytes multiple of 2048, lba: disc LBA of first sector -> bytes multiple of 2352"""
    n=len(data)//2048;s=np.zeros((n,2352),np.uint8)
    s[:,1:11]=255
    m=np.arange(n)+lba+150
    bcd=lambda v:(v//10*16+v%10).astype(np.uint8)
    s[:,12]=bcd(m//4500);s[:,13]=bcd(m//75%60);s[:,14]=bcd(m%75);s[:,15]=1
    s[:,16:2064]=np.frombuffer(data,np.uint8).reshape(n,2048)
    e=np.zeros(n,np.uint32)
    for k in range(2064):e=(e>>8)^_e[(e^s[:,k])&255]
    for k in range(4):s[:,2064+k]=(e>>(8*k))&255
    a,b=_ecc(s,86,24,2,86);s[:,2076:2162]=a;s[:,2162:2248]=b
    a,b=_ecc(s,52,43,86,88);s[:,2248:2300]=a;s[:,2300:2352]=b
    return s.tobytes()
if __name__=='__main__':
    import glob
    f=open(glob.glob('*(Track 3).bin')[0],'rb')
    for l in (45000,45016,381000,520000,548999):
        f.seek((l-45000)*2352);r=f.read(2352*3)
        d=b''.join(r[i*2352+16:i*2352+2064] for i in range(3))
        print(l,encode(l,d)==r)
    f.seek((377000-45000)*2352);r=f.read(2352*3900);z=np.frombuffer(r,np.uint8).reshape(-1,2352)[:,16:2064];print('gap zero',not z.any())
