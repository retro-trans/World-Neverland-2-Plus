"""The "Impy" mini program for the Visual Memory (PLUTODC/WN2PLUTO._VM): 32x8 one-bit speech bubbles, the title and the
name in the console's memory-card screen.  Run directly for a preview:  vmu.py OUT.png"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));F='PLUTODC/WN2PLUTO._VM'
BUBBLES=0x329b;TITLE=0x349b                     # file offsets; a bubble is 8 rows of 4 bytes, text rows 1-5, columns 2-29
G={'A':'.#. #.# ### #.# #.#','B':'##. #.# ##. #.# ##.','D':'##. #.# #.# #.# ##.','E':'### #.. ##. #.. ###','F':'### #.. ##. #.. #..','H':'#.# #.# ### #.# #.#',
'I':'# # # # #','L':'#.. #.. #.. #.. ###','M':'#...# ##.## #.#.# #...# #...#','N':'#..# ##.# #.## #..# #..#','O':'### #.# #.# #.# ###','P':'##. #.# ##. #.. #..','R':'##. #.# ##. #.# #.#',
'S':'### #.. ### ..# ###','U':'#.# #.# #.# #.# ###','Y':'#.# #.# .#. .#. .#.','!':'# # # . #','?':'### ..# .#. ... .#.','.':'. . . . #',' ':'. . . . .',
'~':'............... ............... ..##..##..##..# ##..##..##..##. ...............','*':'...#.. ...##. .###.# ####.. .##...'}
TEXT=['MYUMYU','FOOOD..','SLEEPY','HUH?','BURP!','NYA~','PUU~','AAH~','....NYU','PYUI *','PYAU *']      # * = music note
BIG={'I':'### .#. .#. .#. .#. .#. ###','M':'#...# ##.## #.#.# #.#.# #...# #...# #...#','P':'####. #...# #...# ####. #.... #.... #....','Y':'#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..'}
def line(t,font):
    rows=None
    for c in t:
        g=font[c].split()
        rows=[a+'.'+b for a,b in zip(rows,g)] if rows else g
    return rows
def put(d,o,x,rows):
    for y,r in enumerate(rows):
        for k,c in enumerate(r):
            p=o+4*y+(x+k)//8;b=0x80>>(x+k)%8
            d[p]=d[p]|b if c=='#' else d[p]&~b
def draw(d):
    assert d[0x200:0x20c]==b'PLUTO_IMUPPI'
    for i,t in enumerate(TEXT):
        o=BUBBLES+32*i;assert d[o+28:o+32]==b'\x3f\xf9\xff\xfc',i     # the lower edge of the bubble
        put(d,o,3,['.'*26]);put(d,o+4,1,['.'*30]*5);put(d,o+24,3,['.'*26])
        r=line(t,G);w=len(r[0]);assert w<=28,(t,w);put(d,o+4,2+(28-w)//2,r)
    put(d,TITLE,0,['.'*32]*7);r=line('IMPY',BIG);put(d,TITLE,(32-len(r[0]))//2,r)
    d[0x210:0x230]=b'Pluto Republic: Impy'.ljust(32)
    return d
def load():return bytearray(open(os.path.join(os.path.dirname(HERE),'work','source','disc',*F.split('/')),'rb').read())
def apply(b):b.files[F]=draw(load());b.log.append('mini program: %d bubbles, title, name'%len(TEXT))
if __name__=='__main__':
    from PIL import Image
    a=load();b=draw(bytearray(a));im=Image.new('L',(70,152),180)
    for k,d in enumerate((a,b)):
        for y in range(152):
            for x in range(32):im.putpixel((k*36+1,y) if 0 else (k*36+x,y),0 if d[BUBBLES-8+4*y+x//8]>>(7-x%8)&1 else 255)
    im.resize((560,1216)).save(sys.argv[1])
