"""Tiny SH-4 assembler (only what the hooks need).  asm(text, base, symbols) -> (bytes, labels)
Literals:  ldi #imm|label,Rn   -> mov.l from an automatic pool (flushed at .pool or end)"""
import re,struct
def R(s):
    m=re.fullmatch(r'r(\d+)',s);assert m,s;return int(m.group(1))
def asm(src,base,sym=None):
    sym=dict(sym or {});out=[];fix=[];pool=[];labels={}
    pc=lambda:base+2*len(out)
    def val(t):
        t=t.strip().lstrip('#')
        m=re.fullmatch(r'([A-Za-z_]\w*)([+-]\w+)?',t)
        if m and not re.fullmatch(r'-?\d.*',t):return ('sym',m.group(1),int(m.group(2) or '0',0))
        return int(t,0)
    def flush():
        if not pool:return
        if pc()&2:out.append(9)
        seen={}
        for idx,rn,v in pool:
            if v not in seen:
                seen[v]=pc();fix.append(('lit',len(out),v,None));out.extend([0,0])
            at=base+2*idx;d=seen[v]-((at+4)&~3);assert 0<=d//4<256,('pool range',v);out[idx]=0xd000|rn<<8|d//4
        pool.clear()
    two={'add':0x300c,'sub':0x3008,'mov':0x6003,'tst':0x2008,'and':0x2009,'or':0x200b,'xor':0x200a,'cmp/eq':0x3000,'cmp/hs':0x3002,'cmp/ge':0x3003,
         'cmp/hi':0x3006,'cmp/gt':0x3007,'extu.b':0x600c,'extu.w':0x600d,'exts.w':0x600f,'exts.b':0x600e,'neg':0x600b,'mul.l':0x0007,'div1':0x3004,'swap.b':0x6008}
    one={'shll':0x4000,'shlr':0x4001,'shll2':0x4008,'shlr2':0x4009,'shll8':0x4018,'shlr8':0x4019,'shll16':0x4028,'shlr16':0x4029,'cmp/pl':0x4015,'cmp/pz':0x4011,'dt':0x4010,'movt':0x0029,'rotcl':0x4024}
    zero={'nop':9,'rts':0xb,'div0u':0x19,'clrt':8,'sett':0x18}
    for ln in src.split('\n'):
        ln=ln.split(';')[0].strip()
        if not ln:continue
        while True:
            m=re.match(r'([A-Za-z_]\w*):\s*',ln)
            if not m:break
            assert m.group(1) not in labels,m.group(1);labels[m.group(1)]=pc();ln=ln[m.end():]
        if not ln:continue
        op,*rest=ln.split(None,1);a=re.findall(r'@\([^)]*\)|[^,\s]+',rest[0]) if rest else []
        if op=='.pool':flush();continue
        if op=='.align':
            while pc()%int(a[0]):out.append(9)
            continue
        if op=='.long':
            for x in a:fix.append(('lit',len(out),val(x),None));out.extend([0,0])
            continue
        if op=='.space':
            out.extend([0]*(int(a[0],0)//2));continue
        if op=='ldi':pool.append((len(out),R(a[1]),val(a[0])));out.append(0);continue
        if op in('bra','bsr','bt','bf','bt/s','bf/s'):fix.append((op,len(out),a[0],None));out.append(0);continue
        if op in zero:out.append(zero[op]);continue
        if op in one:out.append(one[op]|R(a[0])<<8);continue
        if op in('jmp','jsr'):out.append((0x402b if op=='jmp' else 0x400b)|R(a[0][1:])<<8);continue
        if op=='sts.l':
            out.append((0x4022 if a[0]=='pr' else 0x4012)|R(a[1][2:])<<8);continue
        if op=='lds.l':out.append((0x4026 if a[1]=='pr' else 0x4016)|R(a[0][1:-1])<<8);continue
        if op=='sts':out.append({'macl':0x001a,'mach':0x000a,'pr':0x002a}[a[0]]|R(a[1])<<8);continue
        if op.startswith('mov.'):
            z='bwl'.index(op[4]);s,d=a;sc=1<<z
            if s[0]=='@':
                n=R(d);b=s[1:]
                if b[0]=='(':
                    x,y=[q.strip() for q in b[1:-1].split(',')]
                    if x=='r0':out.append(0x000c|z|n<<8|R(y)<<4)
                    else:
                        k=int(x,0);assert k%sc==0 and 0<=k//sc<16
                        if z==2:out.append(0x5000|n<<8|R(y)<<4|k//4)
                        else:assert n==0;out.append((0x8400 if z==0 else 0x8500)|R(y)<<4|k//sc)
                elif b[-1]=='+':out.append(0x6004|z|n<<8|R(b[:-1])<<4)
                else:out.append(0x6000|z|n<<8|R(b)<<4)
            else:
                m_=R(s);b=d[1:]
                if b[0]=='(':
                    x,y=[q.strip() for q in b[1:-1].split(',')]
                    if x=='r0':out.append(0x0004|z|R(y)<<8|m_<<4)
                    else:
                        k=int(x,0);assert k%sc==0 and 0<=k//sc<16
                        if z==2:out.append(0x1000|R(y)<<8|m_<<4|k//4)
                        else:assert m_==0;out.append((0x8000 if z==0 else 0x8100)|R(y)<<4|k//sc)
                elif b[0]=='-':out.append(0x2004|z|R(b[1:])<<8|m_<<4)
                else:out.append(0x2000|z|R(b)<<8|m_<<4)
            continue
        if a and a[0][0]=='#':
            v=val(a[0])
            if op=='mov':assert -128<=v<128,ln;out.append(0xe000|R(a[1])<<8|v&255);continue
            if op=='add':assert -128<=v<128,ln;out.append(0x7000|R(a[1])<<8|v&255);continue
            if op=='cmp/eq':assert a[1]=='r0' and -128<=v<128;out.append(0x8800|v&255);continue
            if op in('and','tst','or'):assert a[1]=='r0' and 0<=v<256;out.append({'and':0xc900,'tst':0xc800,'or':0xcb00}[op]|v);continue
        if op in two:
            m_,n=R(a[0]),R(a[1]);out.append(two[op]|n<<8|m_<<4);continue
        raise SyntaxError(ln)
    flush()
    sym.update(labels)
    for k,i,v,_ in fix:
        if k=='lit':
            if isinstance(v,tuple):v=sym[v[1]]+v[2]
            v&=0xffffffff;out[i]=v&0xffff;out[i+1]=v>>16
        else:
            d=(sym[v]-(base+2*i+4))//2
            if k in('bra','bsr'):assert -2048<=d<2048;out[i]=(0xa000 if k=='bra' else 0xb000)|d&0xfff
            else:assert -128<=d<128,(k,v);out[i]={'bt':0x8900,'bf':0x8b00,'bt/s':0x8d00,'bf/s':0x8f00}[k]|d&255
    return struct.pack('<%dH'%len(out),*out),labels
