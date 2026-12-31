"""Every name of the ready-made worlds (INITDATA.BIN, DEMODATA.BIN) must be in the name table of the build."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import build
b=build.Build();b.font();k,n,s=b.nametable();K={k[8*i:8*i+6] for i in range(n)};bad={};m=0
for f in('INITDATA.BIN','DEMODATA.BIN'):
    d=open('work/source/disc/PLUTODC/'+f,'rb').read()
    for w in range(len(d)//0x13000):
        W=d[w*0x13000:(w+1)*0x13000]
        for o in[0xaf0+i*0x1cc+j for i in range(125) for j in(0x191,0x197)]+[0xf96e+6*i for i in range(18)]:
            q=W[o:o+6]
            if q[:1]!=b'\0':
                m+=1
                if q not in K:bad.setdefault(q.hex(),(f,w,hex(o),''.join(b.cs[c] for c in q if c)))
print(n,'names in the table;',m,'uses checked; not covered:',bad);sys.exit(bool(bad))
