"""Build the English disc.  usage: build.py [--no-disc]
Inputs: original tracks (read-only), work/translation/en/*.json, tools/hooks.s, tools/font.
Output: work/output/WN2Plus-en.cue + track bins (tracks 1-2 are hard links/copies of the originals)."""
import sys,os,json,struct,re,glob,shutil
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
ROOT=os.path.dirname(HERE);os.chdir(ROOT)
import numpy as np
from asm import asm
import vwf,extract,cdsector,keys,speech,tagfont,layout,centre
from gdfs import Track,BASE as LBA0
SRC='work/source/disc/';TR='work/translation/en/'
B=0x8c010000;PACK=0x8c543240
CHARSET=0x11eea8;FAMILY=(0x127030,1000);GIVEN=(0x13ff78,2000)
OLD_HEAPLIT=0x8c013920
H_LEADS=range(0x11,0x1f)
def loadj(n,d=None):
    p=TR+n
    return json.load(open(p,encoding='utf-8')) if os.path.exists(p) else ({} if d is None else d)
class Build:
    def __init__(s):
        s.D=bytearray(open(SRC+'1ST_READ.BIN','rb').read());s.O=bytes(s.D)
        s.files={};s.log=[];s.pool=bytearray();s.poolidx={}
        i=CHARSET;cs=[]
        while s.O[i]:cs.append(s.O[i:i+2].decode('cp932','replace'));i+=2
        s.cs=cs
    def w32(s,a,v):struct.pack_into('<I',s.D,a-B,v)
    def r32(s,a):return struct.unpack_from('<I',s.O,a-B)[0]
    # ---- font ----
    def font(s):
        g=bytearray(open(SRC+'PLUTODC/GRPDATA.BIN','rb').read());tim=bytearray(open(SRC+'PLUTODC/VRAM23.TIM','rb').read())
        cs=s.cs;m=[cs.index('？')]*128
        letters='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
        kanji=[i for i,c in enumerate(cs[:256]) if '\u4e00'<=c<='\u9fff' and i not in(11,)]
        s.lettercode={}
        for ch in letters:
            fw=chr(ord(ch)+0xfee0)
            i=cs.index(fw) if fw in cs[:256] and ch!='d' else kanji.pop(0)
            m[ord(ch)]=i;s.lettercode[ch]=i
        for ch in '0123456789':m[ord(ch)]=cs.index(chr(ord(ch)+0xfee0))
        high=[i for i,c in enumerate(cs) if i>=256 and '\u4e00'<=c<='\u9fff'][:200]
        for ch in vwf.FONT:
            if ord(ch)<128 and not ch.isalnum():m[ord(ch)]=high.pop(0)
        m[32]=high.pop(0);m[ord('&')]=cs.index('＆')
        s.space=m[32];s.amap=m
        for c in range(33,127):
            ch=chr(c)
            if ch in vwf.FONT:s.putglyph(g,tim,m[c],vwf.cell(ch),vwf.adv(ch))
        s.putglyph(g,tim,m[32],[[0]*12 for _ in range(12)],vwf.SPACE)
        m[15]=high.pop(0);s.putglyph(g,tim,m[15],[[0]*12 for _ in range(12)],1)      # filler byte, 1 px
        # keyboards and passwords: 12 px wide Latin glyphs in the kana slots; the stored codes do not change
        for k,ch in keys.MONO.items():
            a=(2819+cs.index(k))*36;b=(2819+m[ord(ch)] if ord(ch)<128 else 2819+cs.index(ch))*36
            w,=struct.unpack_from('<H',g,b+8);g[a:a+36]=g[b:b+36];struct.pack_into('<H',g,a+8,12)
        tagfont.draw(tim)
        for ch,i in s.lettercode.items():
            s.D[CHARSET+2*i]=ord(ch);s.D[CHARSET+2*i+1]=0x20
        s.files['PLUTODC/GRPDATA.BIN']=g;s.files['PLUTODC/VRAM23.TIM']=tim
    def putglyph(s,g,tim,i,cell,w):
        o=(2819+i)*36;tp,u,v=struct.unpack_from('<HBB',g,o+12)
        struct.pack_into('<H',g,o+8,w)
        X=(tp&15)*64;assert tp>>4&1
        for y in range(12):
            for x in range(12):
                vx=X*4+u+x;vy=v+y                       # vram nibble coordinates, y relative to 256
                k,base=((320*4),20) if vx<416*4 else ((416*4),49192)
                p=base+vy*192+(vx-k)//2;n=(vx-k)&1
                c={0:0,1:10,2:9}[cell[y][x]]
                tim[p]=(tim[p]&(0xf0 if not n else 0x0f))|(c<<(4*n))
    # ---- strings ----
    def intern(s,b):
        if b not in s.poolidx:
            while len(s.pool)%4:s.pool.append(0)
            s.poolidx[b]=len(s.pool);s.pool+=b+b'\0'
        return s.poolidx[b]
    @staticmethod
    def enc(t):
        t=t.replace('\u2026','...').replace('\u2019',"'").replace('\u201c','"').replace('\u201d','"').replace('\u2014','-').replace('{ord}','\x0e').replace('{0}','\x0f')
        pos=re.findall(r'%(\d)\$',t)
        if pos:
            assert not re.search(r'%(?!\d\$|%)',t),t
            t='\x1f'+''.join(pos)+'\x1f'+re.sub(r'%\d\$','%',t)
        out=b''
        for c in t:out+=c.encode('ascii') if ord(c)<128 else c.encode('cp932')
        return out
    def strings(s):
        en=loadj('strings.json');over=loadj('overrides.json');en.update(keys.strings())
        assert len(over['1c5212'])==16,'the load prompt skips exactly 16 bytes of save title'
        s.occ=[];miss=0
        first={}
        # prompts centred line by line: x of each line, plus leading spaces where x would not fit the instruction
        s.centre,pad=centre.find(dict(extract.scan()),en,over)
        for o,t in extract.scan():
            first.setdefault(t,'%06x'%o);k='%06x'%o
            e=over.get(k,en.get(first[t]))
            if e is None:miss+=1;continue
            if o in pad:e=re.sub(r'^((?:&[0-9])*)',lambda m:m.group(1)+' '*round(pad[o]/vwf.adv(' ')),e)
            s.occ.append((o,len(t.encode('cp932')),s.enc(e)))
        s.log.append('untranslated occurrences: %d'%miss)
    def place(s,strbase):
        bad=[];short=[]
        def token(b):
            idx=(strbase+s.intern(b))//4
            assert idx<14<<14
            return bytes([0x11+(idx>>14),0x80|idx>>7&127,0x80|idx&127])
        for o,n,b in s.occ:
            if len(b)<=n:s.D[o:o+n]=b+bytes(n-len(b));continue
            if n<3:
                if s.O[o+2:o+4]==b'\0\0' and struct.pack('<I',B+o+3) not in s.O:n=3
                else:short.append((o,b));continue
            s.D[o:o+n]=token(b)+bytes(n-3)
        for o,b in short:                       # no room for a token: move the pointers instead
            hit=s.repoint(o,PACK+strbase+s.intern(b))
            if not hit:bad.append((hex(o),b))
        s.short=len(short)-len(bad)
        # speech rows: whole English sentence in the first of the five slots
        n=0
        for l in open(TR+'speech.tsv',encoding='utf-8'):
            i,t=l.rstrip('\n').split('\t',1);a=speech.BASE+20*int(i)
            struct.pack_into('<5I',s.D,a,PACK+strbase+s.intern(s.enc(t)),0,0,0,0);n+=1
        s.log.append('speech rows %d, short strings repointed %d'%(n,s.short))
        if bad:s.log.append('NO ROOM: %r'%bad)
    def repoint(s,o,new):
        """Redirect every reference to file offset o: absolute literals, or base+offset pairs built by the compiler."""
        import sh4
        hit=0
        s.offsets()
        for l in sh4.refs(B+o):
            if l in s._base:
                if l in s._raw:s.log.append('BASE literal %x also used directly for %06x'%(l,o))
                continue
            s.w32(l,new);hit+=1
        if o in s._imm:s.log.append('add #imm reference to moved string %06x at %s'%(o,[hex(x) for x in s._imm[o]]))
        for lo,base in s.offsets().get(o,()):s.w32(lo,(new-base)&0xffffffff);hit+=1
        return hit
    def offsets(s):
        """{file offset: [(address of the offset literal, base)]} for  mov.l base,Ra / mov.l off,Rb / add"""
        if hasattr(s,'_off'):return s._off
        import sh4
        out={};R={};s._base=set();s._imm={};s._raw=set();call=end=0
        for x in range(B,B+0x11e000,2):
            w=sh4.u16(x);op=w>>12;n=w>>8&15;m=w>>4&15;l=sh4.lit(x)
            if op==0xd and l-B+4<=len(s.O):R[n]=(l,sh4.u32(l))
            elif op==3 and w&15==0xc:
                p,q=R.get(n),R.get(m)
                for u,v in ((p,q),(q,p)):
                    if u and v and B+0x11e000<=u[1]<B+0x1c8480 and 0<v[1]<0x10000:
                        s._base.add(u[0]);out.setdefault(u[1]+v[1]-B,set()).add((v[0],u[1]))
                R.pop(n,None)
            elif op==7:
                v=R.pop(n,None);k=(w&255)-(256 if w&128 else 0)
                if v and B+0x11e000<=v[1]<B+0x1c8480:s._base.add(v[0]);s._imm.setdefault(v[1]+k-B,[]).append(x)
            elif op in(6,0xe,9,5) or op==2 and w&15>=8 or op==3 and w&15>=8 or op==0 and w&15>=0xa:R.pop(n,None)
            elif w==0x000b:end=x+2
            if call==x-2:                                       # after the delay slot: r4-r7 still holding a plain literal are direct uses
                for k in range(4,8):
                    if k in R:s._raw.add(R[k][0])
                for k in range(8):R.pop(k,None)
            if end==x:R={}
            if w&0xf0ff==0x400b or w&0xf0ff==0x402b:call=x
        # an offset literal shared by several bases cannot be moved
        use={}
        for o,v in out.items():
            for l,b in v:use.setdefault(l,set()).add((o,b))
        s._off={o:[t for t in v if len(use[t[0]])==1] for o,v in out.items()}
        return s._off
    # ---- names ----
    def codestr(s):
        kana=dict(zip('アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワンガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポヴヲァィゥェォャュョッー',
          'a i u e o ka ki ku ke ko sa shi su se so ta chi tsu te to na ni nu ne no ha hi fu he ho ma mi mu me mo ya yu yo ra ri ru re ro wa n ga gi gu ge go za ji zu ze zo da ji zu de do ba bi bu be bo pa pi pu pe po vu o a i u e o ya yu yo'.split()+['','']))
        inv={i:c for c,i in s.lettercode.items()};out=b''
        for i in range(256):
            c=s.cs[i]
            if i in inv:b=inv[i].encode()
            elif '\u3041'<=c<='\u3093':b=kana[chr(ord(c)+0x60)].encode()
            elif c in kana:b=kana[c].encode()
            elif '０'<=c<='９':b=chr(ord(c)-0xfee0).encode()
            elif c in '・．':b=b'.'
            elif c=='－':b=b'-'
            elif c=='　':b=b' '
            else:b=c.encode('cp932')
            out+=b.ljust(4,b'\0')
        return out
    def nametable(s):
        nm=loadj('names.json');rows={}
        for a,n in (FAMILY,GIVEN):
            for i in range(n):
                k=s.O[a+6*i:a+6*i+6];jp=''.join(s.cs[c] for c in k if c)
                if jp in nm:rows[k]=nm[jp]
        for jp,e in nm.items():
            if all(c in s.cs[:256] for c in jp) and len(jp)<=6:rows.setdefault(bytes(s.cs.index(c) for c in jp).ljust(6,b'\0'),e)
        keys=b'';st=b''
        for k in sorted(rows):
            keys+=k+struct.pack('<H',len(st)//2);b=s.enc(rows[k])+b'\0';st+=b+b'\0'*(len(b)&1)
        if not keys:keys=b'\xff'*8
        return keys,len(keys)//8,st
    # ---- code ----
    def pack(s):
        keys,nc,nst=s.nametable();cst=s.codestr()
        names='PACK VPRINTF ASCII_MAP CHARSET DRAWGLYPH GLYPHW SPACE_GLYPH BOXALLOC NAME_COUNT NAME_KEYS NAME_STR NAME_ROT NAME_BUF CODE_STR COL_ROT COL_BUF COLCHARS TAGMAP TAG_PAL TAG_PLAQUE TAGGLYPH LATIN CUES SUB_FONT SUB_CUR SUB_MAP SUB_MAPEND SUB_LONGS MWVSYNC YUVSEND YUVWAIT'.split()
        import subs
        src=open(HERE+'/hooks.s').read()+open(HERE+'/subs.s').read().replace('#SUB_TOP','#%d'%subs.ROW0).replace('#SUB_BOT','#%d'%(subs.ROW0+subs.ROWS));n=len(asm(src,PACK,dict.fromkeys(names,0))[0])
        p=PACK+(n+31&~31);sym={}
        def put(name,b,al=4):
            nonlocal p
            p=(p+al-1)&~(al-1);sym[name]=p;parts.append((p,b));p+=len(b)
        parts=[]
        sym.update(PACK=PACK,VPRINTF=0x8c010a54,CHARSET=B+CHARSET,DRAWGLYPH=0x8c0145f4,GLYPHW=0x8c0144f8,SPACE_GLYPH=s.space,BOXALLOC=0x8c014134,NAME_COUNT=nc,COLCHARS=0x8c12f730,TAG_PAL=0x8c388860,TAG_PLAQUE=0x8c1d8b1c,TAGGLYPH=0x8c12cb80)
        put('HEAPBASE',b'\0'*4);put('ASCII_MAP',struct.pack('<128H',*s.amap));put('NAME_KEYS',keys,8);put('NAME_STR',nst);put('CODE_STR',cst)
        put('TAGMAP',tagfont.table());put('LATIN',bytes(0 if '\u3041'<=c<='\u30fe' or '\u4e00'<=c<='\u9fff' and i not in s.lettercode.values() else 1 for i,c in enumerate(s.cs[:256])));put('NAME_ROT',b'\0'*4);put('COL_ROT',b'\0'*4);put('NAME_BUF',bytes(512),32);put('COL_BUF',bytes(256),32)
        put('SUB_FONT',subs.font());put('SUB_CUR',b'\0'*4);p=(p+3)&~3;put('CUES',subs.tables(p));put('SUB_MAP',bytes(subs.W*subs.ROWS),32)
        sym.update(SUB_MAPEND=sym['SUB_MAP']+subs.W*subs.ROWS,SUB_LONGS=subs.W*subs.ROWS//4,MWVSYNC=0x8c20c8d8,YUVSEND=0x8c1ea2e0,YUVWAIT=0x8c1ea6c0)
        p=(p+3)&~3;strbase=p-PACK
        s.place(strbase)
        parts.append((p,bytes(s.pool)));end=p+len(s.pool);end=(end+63)&~31
        code,lab=asm(src,PACK,sym);assert len(code)==n
        blob=bytearray(end-PACK);blob[:n]=code
        for a,b in parts:blob[a-PACK:a-PACK+len(b)]=b
        struct.pack_into('<I',blob,sym['HEAPBASE']-PACK,end)
        s.lab=lab;s.sym=sym
        s.log.append('pack %d bytes (code %d, strings %d) %x-%x'%(len(blob),n,len(s.pool),PACK,end))
        # entry trampolines
        for a,l in ((0x8c013264,'h_strcpy'),(0x8c0130ec,'h_strcat'),(0x8c112a44,'h_cpyend'),(0x8c0130b0,'h_sprintf'),(0x8c014598,'h_glyph'),(0x8c014548,'h_draw'),
                    (0x8c0141a0,'h_append'),(0x8c014038,'h_msgbox'),(0x8c013fcc,'h_itoa'),(0x8c013eb4,'h_name'),(0x8c013f2c,'h_namecol'),(0x8c12ca10,'h_tag')):
            if l in os.environ.get('NOHOOK','').split(','):continue
            t=lab[l]
            q=2 if l in('h_strcpy','h_strcat') else 1        # register the callee may change
            c=struct.pack('<4HI' if a%4==0 else '<3HI',*([0xd001|q<<8,0x402b|q<<8]+[9]*(2 if a%4==0 else 1)+[t]))
            s.D[a-B:a-B+len(c)]=c
        # name entry screens: letters in the 12 px boxes
        s.code(0x8c03a55a,[0x64e3,0xd002,0x400b,0x34ac,0xa003,9,9],0x8c03a568,lab['h_cells'])
        s.code(0x8c04412a,[0xd002,0x400b,9,0xa003,9],0x8c044134,lab['h_cells'],[9])
        # movie subtitles
        if 'subs' not in os.environ.get('NOHOOK',''):
            for a,o,l in((0x8c045850,0x8c20c8d8,'h_movie'),(0x8c10ad18,0x8c20c8d8,'h_movie'),(0x8c1f4630,0x8c1ea2e0,'h_yuv')):
                assert s.r32(a)==o;s.w32(a,lab[l])
        # save file descriptions: English name instead of the kana-to-romaji table
        for a,cp,lit,n in ((0x8c1080e0,[0x64d3,0x7426],0x8c108164,0x8c10818c),(0x8c118522,[0x64d3,0x34cc],0x8c11859c,0x8c1185b4)):
            cat,dst,end=(0x8c10816c,12,0x8c10810a) if a==0x8c1080e0 else (0x8c1185a4,11,0x8c11854c)
            assert s.r32(lit)==n;s.w32(lit,0x8c013eb4);pc=lambda k:(a+2*k+4)&~3
            s.code(a,cp+[0xd000|(lit-pc(2))//4,0x400b,9,0x6503,0xd000|(cat-pc(6))//4,0x400b,0x6403|dst<<4,0xa000|(end-(a+18)-4)//2,9])
        layout.apply(s)
        for ad,x,n,*_ in s.centre:
            assert s.O[ad-B:ad-B+2]==bytes([x&255,0xe4]),hex(ad);s.D[ad-B]=n
        s.log.append('centred lines: %d'%len(s.centre))
        # strlen() used as text width by the UI code
        import sh4
        for l in sh4.refs(0x8c013120) if 'textw' not in os.environ.get('NOHOOK','') else []:
            if 0x8c013200<=l<0x8c120000:      # above that: SDK code measuring file names
                us=sh4.litusers(l)
                if any(0x8c0401f0<=u<0x8c040210 for u in us):continue
                s.w32(l,lab['h_textw'])
        # name plates: the plate is drawn as long as the text
        k=0
        for l in sh4.refs(0x8c015ce0):
            for u in sh4.litusers(l):
                for x in range(u-2,u-62,-2):
                    w=sh4.u16(x)
                    if w>>12==0xd and sh4.u32(sh4.lit(x))==0x8c013120:
                        q=sh4.lit(x);assert len(list(sh4.litusers(q)))==1,hex(q)
                        s.w32(q,lab['h_platew']);k+=1;break
        s.log.append('name plates: %d'%k)
        assert s.r32(OLD_HEAPLIT)==0x8c21fe04;s.w32(OLD_HEAPLIT,sym['HEAPBASE'])
        # boot stub + pack behind the image
        n0=len(s.D)
        while len(s.D)%32:s.D.append(0)
        a=B+len(s.D);psrc=a+64
        while len(blob)%4:blob.append(0)
        st,_=asm(open(HERE+'/boot.s').read(),a,dict(PACK_SRC=psrc,PACK_DST_P2=(PACK&0x1fffffff)|0xa0000000,PACK_WORDS=len(blob)//4,C_START=0x8c1d8c54))
        assert len(st)<=64
        s.D+=st.ljust(64,b'\0')+blob
        assert B+len(s.D)<PACK
        assert s.r32(0x8c01002c)==0x8c1d8c54;s.w32(0x8c01002c,a)
        s.files['1ST_READ.BIN']=s.D
    def code(s,a,ops,lit=None,val=0,tail=()):
        b=struct.pack('<%dH'%len(ops),*ops)
        if lit:assert a+len(b)==lit and lit%4==0;b+=struct.pack('<I',val)+struct.pack('<%dH'%len(tail),*tail)
        s.D[a-B:a-B+len(b)]=b
    # ---- disc ----
    def disc(s,out='work/output'):
        os.makedirs(out,exist_ok=True)
        t=Track();fl={n:(l,z) for n,l,z in t.walk()}
        src=glob.glob('*(Track 3).bin')[0];dst=out+'/track03.bin'
        for i in (1,2):
            q=out+'/track%02d.bin'%i
            if not os.path.exists(q):os.link(glob.glob('*(Track %d).bin'%i)[0],q)
        man=out+'/.sectors.json';prev=json.load(open(man)) if os.path.exists(man) and os.path.exists(dst) else None
        if prev is None:shutil.copyfile(src,dst);prev=[]
        w={}
        for n,d in s.files.items():
            l,z=fl[n];d=bytes(d)
            if n=='1ST_READ.BIN' or len(d)>(z+2047)//2048*2048:
                assert n=='1ST_READ.BIN',(n,len(d),z)
                nl=380949-((len(d)+2047)//2048)-16;s.dirent(t,n,nl,len(d),w);l=nl
            else:assert len(d)==z,(n,len(d),z)
            for k in range((len(d)+2047)//2048):w[l+k]=d[k*2048:k*2048+2048].ljust(2048,b'\0')
        with open(src,'rb') as fs,open(dst,'r+b') as fd:
            for l in prev:
                if l not in w:
                    fs.seek((l-LBA0)*2352);fd.seek((l-LBA0)*2352);fd.write(fs.read(2352))
            ls=sorted(w);i=0
            while i<len(ls):
                j=i
                while j+1<len(ls) and ls[j+1]==ls[j]+1 and j-i<4000:j+=1
                fd.seek((ls[i]-LBA0)*2352);fd.write(cdsector.encode(ls[i],b''.join(w[x] for x in ls[i:j+1])));i=j+1
        json.dump(ls,open(man,'w'))
        open(out+'/WN2Plus-en.cue','w').write('REM SINGLE-DENSITY AREA\nFILE "track01.bin" BINARY\n  TRACK 01 MODE1/2352\n    INDEX 01 00:00:00\nFILE "track02.bin" BINARY\n  TRACK 02 AUDIO\n    INDEX 00 00:00:00\n    INDEX 01 00:02:00\nREM HIGH-DENSITY AREA\nFILE "track03.bin" BINARY\n  TRACK 03 MODE1/2352\n    INDEX 01 00:00:00\n')
        s.log.append('disc written, %d sectors changed'%len(ls))
    def dirent(s,t,name,lba,size,w):
        root=t.read(LBA0+16,2048);dl,=struct.unpack_from('<I',root,158);dz,=struct.unpack_from('<I',root,166)
        d=bytearray(t.read(dl,dz));i=d.find(name.encode()+b';1');assert i>0
        o=i-33;struct.pack_into('<I',d,o+2,lba);struct.pack_into('>I',d,o+6,lba);struct.pack_into('<I',d,o+10,size);struct.pack_into('>I',d,o+14,size)
        for k in range(dz//2048):w[dl+k]=bytes(d[k*2048:k*2048+2048])
if __name__=='__main__':
    b=Build();b.font();b.strings();keys.table(b);b.pack()
    if os.path.exists(HERE+'/images.py'):
        import images;images.apply(b)
        import labels;labels.apply(b)
        import web,vmu;web.apply(b);vmu.apply(b)
    if '--no-disc' not in sys.argv:b.disc(os.environ.get('OUT','work/output'))
    print('\n'.join(b.log))
