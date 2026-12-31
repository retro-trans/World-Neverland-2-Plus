"""Checks.  verify.py baseline : rebuild untouched files into sectors, compare with the original track 3
            verify.py rebuilt  : read the patched disc back, resolve every string, compare with the translation files"""
import sys,os,glob,struct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import cdsector,build
from gdfs import Track,BASE
def baseline():
    t=Track();src=open(glob.glob('*(Track 3).bin')[0],'rb');bad=n=0
    for name,l,z in t.walk():
        if not any(name.endswith(x) for x in('1ST_READ.BIN','GRPDATA.BIN','.TIM','.DAT','SPOPTION.BIN')):continue
        d=open(build.SRC+name,'rb').read();assert len(d)==z,name
        d=d.ljust((z+2047)//2048*2048,b'\0');src.seek((l-BASE)*2352);o=src.read(len(d)//2048*2352)
        n+=1;ok=cdsector.encode(l,d)==o;bad+=not ok
        if not ok:print('DIFF',name)
    print('baseline: %d files re-encoded, %d differ'%(n,bad));return bad
def rebuilt(out='work/output'):
    b=build.Build();b.font();b.strings();b.pack()
    t=Track(out+'/track03.bin');fs={n:(l,z) for n,l,z in t.walk()};l,z=fs['1ST_READ.BIN'];D=t.read(l,z)
    p=D.rfind(bytes(b.D[-len(b.pool)-64:])[:64]) if 0 else None
    o0=(len(b.O)+31&~31)+64;bad=0;P=build.PACK
    at=lambda v:D[o0+v-P:D.index(b'\0',o0+v-P)] if v>=P else D[v-build.B:D.index(b'\0',v-build.B)]
    w=lambda a:struct.unpack_from('<I',D,a-build.B)[0]
    import sh4,speech;via=0
    for o,n,e in b.occ:
        c=D[o]
        if len(e)>n and n<3 and not 0x11<=c<=0x1e:      # reached through moved pointers
            b.offsets()
            g=[at(w(l)) for l in sh4.refs(build.B+o) if l not in b._base]+[at(w(l)+base&0xffffffff) for l,base in b.offsets().get(o,())]
            via+=1
            if not g or any(x!=e for x in g):bad+=1;print('DIFF ptr %06x'%o,g,e)
            continue
        if 0x11<=c<=0x1e:
            i=((c-0x11)<<14|(D[o+1]&127)<<7|D[o+2]&127)*4;q=o0+i;s=D[q:D.index(b'\0',q)]
        else:s=D[o:D.index(b'\0',o)]
        if s!=e:bad+=1;print('DIFF %06x'%o,s,e) if bad<20 else None
    sp=dict(l.rstrip('\n').split('\t',1) for l in open(build.TR+'speech.tsv',encoding='utf-8'));sb=0
    for i,_ in speech.rows(b.O):
        p=struct.unpack_from('<5I',D,speech.BASE+20*i);tx=b''.join(at(v) for v in p if v)
        if tx!=b.enc(sp.get(str(i),'')):sb+=1;print('DIFF speech',i,tx)
    print('via moved pointers: %d; speech rows: %d checked, %d differ'%(via,len(sp),sb));bad+=sb
    print('rebuilt: %d occurrences read back, %d differ'%(len(b.occ),bad))
    import images,labels,web,vmu
    images.apply(b);labels.apply(b);web.apply(b);vmu.apply(b);pd=0
    b.files.pop('1ST_READ.BIN',None)                       # its strings and speech rows are compared above
    for n,v in b.files.items():
        l,z=fs[n];ok=t.read(l,z)==bytes(v);pd+=not ok
        if not ok:print('PICTURE FILE DIFFERS',n)
    print('changed picture files read back: %d, %d differ'%(len(b.files),pd))
    rest=[n for n,(l,z) in fs.items() if n not in b.files and n!='1ST_READ.BIN'];diff=[]
    for n in rest:
        l,z=fs[n];f=open(build.SRC+n,'rb')
        for k in range(0,z,1<<22):
            m=min(1<<22,z-k)
            if t.read(l+k//2048,m)!=f.read(m):diff.append(n);break
    print('untouched files identical: %d/%d'%(len(rest)-len(diff),len(rest)),*diff);return bad+pd+len(diff)
if __name__=='__main__':sys.exit(bool({'baseline':baseline,'rebuilt':rebuilt}[sys.argv[1]]()))
