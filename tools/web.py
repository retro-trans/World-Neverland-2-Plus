"""The web page the browser opens from the disc (DPWWW/INDEX.HTM): same size, English text."""
import os
HERE=os.path.dirname(os.path.abspath(__file__));F='DPWWW/INDEX.HTM'
# (position in the original file, length in bytes, English)
T=[(5, 21, 'Top page on the GD-ROM'),
(50, 30, 'Pluto Republic Communications Office'),
(384, 45, 'Pluto Republic Communications Office: Entrance'),
(537, 56, '* The way to the WorNeva 2 Plus page and its office'),
(885, 50, 'World Neverland 2 Plus: Pluto Broadcasting Office'),
(1060, 32, '* Dreamcast game news is here'),
(1388, 14, 'Dream Home'),
(1474, 8, '? Hint'),
(1518, 56, 'Set the browser screen to "Full" for an easier view.'),
(1611, 64, 'Press the L or R trigger to call up the menu at any time.')]
def apply(b):
    d=open(os.path.join(os.path.dirname(HERE),'work','source','disc',*F.split('/')),'rb').read();r=d
    for o,n,e in reversed(T):r=r[:o]+e.encode('ascii')+r[o+n:]
    r.decode('ascii');assert len(r)<=len(d),(len(r),len(d))
    b.files[F]=bytearray(r+b' '*(len(d)-len(r)));b.log.append('web page: %d of %d bytes'%(len(r),len(d)))
