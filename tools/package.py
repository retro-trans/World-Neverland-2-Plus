"""Make the patch: compare the original disc with work/output, write a .dcp, apply it to a clean copy and compare every file.
package.py VERSION WORKFOLDER     (WORKFOLDER needs about 7 GB; uses the Retro Trans DCP library: set RETRO_TRANS to your copy of retro-trans-tools)"""
import sys,os,glob,json,hashlib,shutil
from pathlib import Path
sys.path.insert(0,os.environ.get('RETRO_TRANS','../retro-trans-tools'))
from retro_trans import dcp
os.chdir(Path(__file__).resolve().parent.parent)
VER,stage=sys.argv[1],Path(sys.argv[2]).resolve();stage.mkdir(parents=True)
def gdi(name,tracks):
    d=stage/name;d.mkdir();rows=['3'];S=2352
    for n,(src,skip,lba,kind) in enumerate(tracks,1):
        ext='raw' if kind==0 else 'bin';out=d/('track%02d.%s'%(n,ext))
        with open(src,'rb') as f,open(out,'wb') as g:f.seek(skip*S);shutil.copyfileobj(f,g,1<<22)
        rows.append('%d %d %d %d %s 0'%(n,lba,kind,S,out.name))
    p=d/'disc.gdi';p.write_text('\n'.join(rows)+'\n');return str(p)
t=[glob.glob('*(Track %d).bin'%i)[0] for i in(1,2,3)];n1=os.path.getsize(t[0])//2352
pos=[(0,0,4),(150,n1+150,0),(0,45000,4)]             # the audio track file starts with its 2 second gap
src=gdi('clean',[(f,*p) for f,p in zip(t,pos)]);dst=gdi('english',[(f,*p) for f,p in zip(['work/output/track%02d.bin'%i for i in(1,2,3)],pos)])
tmp=stage/'patch.dcp';print(dcp.run('build',dict(source=src,target=dst,output=str(tmp)),stage/'build'),flush=True)
out=stage/'replay';out.mkdir();print(dcp.run('apply',dict(source=src,patch=str(tmp),output=str(out),format='GDI'),stage/'apply'),flush=True)
def files(image,name):
    f=stage/name;dcp.run('inspect',dict(source=str(image),workspace=str(f),extracted=str(f/'files')),f);b=f/'files'
    return {p.relative_to(b).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in b.rglob('*') if p.is_file()}
a,b=files(dst,'expected'),files(next(out.rglob('*.gdi')),'actual');diff=sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
print(len(a),len(b),'files, different:',diff);assert len(a)>500 and set(diff)<={'bootsector/IP.BIN'}
final=Path('work/output/WN2Plus-English-%s.dcp'%VER);shutil.copyfile(tmp,final);print('patch',final,final.stat().st_size,hashlib.sha256(final.read_bytes()).hexdigest())
