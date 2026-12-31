"""Tiny proportional Latin for the name tags above characters (original art, CC0).
Drawn into unused cells of the game's 8x8 tag font.  Rows 1-6 capitals, 3-6 small letters, row 7 descenders."""
import struct
A={}
def c(names,top,*arts):
    for n,a in zip(names,arts):A[n]=(top,a.split('/'))
c('ABCDEFGHIJKLM',1,'.#./#.#/#.#/###/#.#/#.#','##./#.#/##./#.#/#.#/##.','.##/#../#../#../#../.##','##./#.#/#.#/#.#/#.#/##.','###/#../##./#../#../###','###/#../##./#../#../#..','.##/#../#../#.#/#.#/.##','#.#/#.#/###/#.#/#.#/#.#','#/#/#/#/#/#','..#/..#/..#/..#/#.#/.#.','#.#/#.#/##./##./#.#/#.#','#../#../#../#../#../###','#...#/##.##/#.#.#/#.#.#/#...#/#...#')
c('NOPQRSTUVWXYZ',1,'#..#/##.#/##.#/#.##/#.##/#..#','.#./#.#/#.#/#.#/#.#/.#.','##./#.#/#.#/##./#../#..','.#./#.#/#.#/#.#/.#./..#','##./#.#/#.#/##./#.#/#.#','.##/#../.#./..#/..#/##.','###/.#./.#./.#./.#./.#.','#.#/#.#/#.#/#.#/#.#/###','#.#/#.#/#.#/#.#/#.#/.#.','#...#/#...#/#.#.#/#.#.#/#.#.#/.#.#.','#.#/#.#/.#./.#./#.#/#.#','#.#/#.#/#.#/.#./.#./.#.','###/..#/.#./.#./#../###')
c('acemnorsuvwxz',3,'.##/#.#/#.#/.##','.#/#./#./.#','.#./###/#../.##','##.#./#.#.#/#.#.#/#.#.#','##./#.#/#.#/#.#','.#./#.#/#.#/.#.','#.#/##./#../#..','.##/#../..#/##.','#.#/#.#/#.#/.##','#.#/#.#/#.#/.#.','#.#.#/#.#.#/#.#.#/.#.#.','#.#/.#./.#./#.#','###/..#/#../###')
c('gpqy',3,'.##/#.#/.##/..#/##.','##./#.#/#.#/##./#..','.##/#.#/#.#/.##/..#','#.#/#.#/.##/..#/##.')
c('bdfhijklt',1,'#../#../##./#.#/#.#/##.','..#/..#/.##/#.#/#.#/.##','.#/#./##/#./#./#.','#../#../##./#.#/#.#/#.#','#/./#/#/#/#','.#/../.#/.#/.#/.#/#.','#../#../#.#/##./##./#.#','#/#/#/#/#/#','#./#./##/#./#./.#')
c("'-.",1,'#/#','././././.'.replace('.','..')[:0]+'../../../##','./././././#')
c('0123456789',1,'.#./#.#/#.#/#.#/#.#/.#.','.#/##/.#/.#/.#/.#','##./..#/..#/.#./#../###','##./..#/.#./..#/..#/##.','#.#/#.#/#.#/###/..#/..#','###/#../##./..#/..#/##.','.##/#../##./#.#/#.#/.#.','###/..#/..#/.#./.#./.#.','.#./#.#/.#./#.#/#.#/.#.','.#./#.#/#.#/.##/..#/##.')
def slot(ch):
    o=ord(ch)
    if ch.isdigit():return 0x90+o-48
    if ch in "'-.":return 0x8b+"'-.".index(ch)
    return o if o<0x70 else 0x80+o-0x70
def adv(ch):return 3 if ch==' ' else max(map(len,A[ch][1]))+1
def width(s):return sum(adv(c) if ord(c)<128 else 8 for c in s)
def table():
    b=bytearray(256)
    for i in range(128):
        ch=chr(i)
        if ch in A or ch==' ':b[2*i]=slot(ch) if ch!=' ' else 0x40;b[2*i+1]=adv(ch)
        else:b[2*i]=0x40
    return bytes(b)
def draw(tim):
    for ch,(top,rows) in A.items():
        s=slot(ch);assert 0x40<=s<0x70 or 0x7b<=s<=0xa5
        for y,r in enumerate(rows):
            for x in range(min(8,len(r)+1)):
                v=0xf if x<len(r) and r[x]=='#' else 0xe if x and r[x-1]=='#' else 0
                p=20+((s>>4)*8+top+y)*192+(64*4+(s&15)*8+x)//2;n=x&1          # page at x=384 of a strip starting at 320
                assert top+y<8
                tim[p]=tim[p]&(0x0f if n else 0xf0)|v<<(4*n)
if __name__=='__main__':
    import sys,json
    from PIL import Image
    nm=sorted(set(json.load(open('work/translation/en/names.json',encoding='utf-8')).values()))
    print('wider than the largest plaque:',[(n,width(n)) for n in nm if width(n)>50])
    T=sys.argv[2:];S=Image.new('RGB',(70,14*len(T)),(180,0,40))
    for i,t in enumerate(T):
        x=5
        for ch in t:
            if ch!=' ':
                for y,r in enumerate(A[ch][1]):
                    for k in range(len(r)+1):
                        if k<len(r) and r[k]=='#':S.putpixel((x+k,i*14+2+A[ch][0]+y),(255,255,255))
                        elif k and r[k-1]=='#':S.putpixel((x+k,i*14+2+A[ch][0]+y),(90,0,30))
            x+=adv(ch)
    S.resize((S.width*6,S.height*6),0).save(sys.argv[1])
