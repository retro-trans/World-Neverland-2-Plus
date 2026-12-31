"""Make the release files: compare the original disc with work/output and write a .dcp that carries its own check values,
plus the records Retro Trans Automatic needs. check_release.py then applies the patch and compares.
package.py VERSION WORKFOLDER COMMIT     (WORKFOLDER must be new and needs about 7 GB; COMMIT is the source commit of the build.
Uses the Retro Trans library: set RETRO_TRANS to your copy of retro-trans-tools)
Writes WORKFOLDER/ready and work/output/WN2Plus-English-VERSION.dcp"""
import sys,os,glob,json,hashlib,shutil,zipfile
from pathlib import Path
sys.path.insert(0,os.environ.get('RETRO_TRANS','../retro-trans-tools'))
from retro_trans import dcp
ID=[dict(platform='Dreamcast',kind='product-id',id='T5303M')];GAME=dict(game_id='world-neverland-2-plus',game_name='World Neverland 2 Plus')
sha=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def gdi(d,tracks):
    d.mkdir();rows=['3'];S=2352
    for n,(src,skip,lba,kind) in enumerate(tracks,1):
        out=d/('track%02d.%s'%(n,'raw' if kind==0 else 'bin'))
        with open(src,'rb') as f,open(out,'wb') as g:f.seek(skip*S);shutil.copyfileobj(f,g,1<<22)
        rows.append('%d %d %d %d %s 0'%(n,lba,kind,S,out.name))
    p=d/'disc.gdi';p.write_text('\n'.join(rows)+'\n',newline='\n');return p
def main(ver,stage,commit):
    os.chdir(Path(__file__).resolve().parent.parent);stage=Path(stage).resolve();stage.mkdir(parents=True);ready=stage/'ready';ready.mkdir()
    cue=next(p for p in glob.glob('*.cue'));t=[glob.glob('*(Track %d).bin'%i)[0] for i in(1,2,3)];n1=os.path.getsize(t[0])//2352
    pos=[(0,0,4),(150,n1+150,0),(0,45000,4)]             # the audio track file starts with its 2 second gap
    src=gdi(stage/'clean',[(f,*p) for f,p in zip(t,pos)]);dst=gdi(stage/'english',[(f,*p) for f,p in zip(['work/output/track%02d.bin'%i for i in(1,2,3)],pos)])
    a,b=dcp.inspect_disc(src,stage/'i1'),dcp.inspect_disc(dst,stage/'i2');shutil.rmtree(stage/'i1');shutil.rmtree(stage/'i2')
    assert a['bootsector_invariant_sha256']==b['bootsector_invariant_sha256'] and a['audio_content']==b['audio_content']
    diff=sorted(k for k in set(a['files'])|set(b['files']) if a['files'].get(k)!=b['files'].get(k) and not k.lower().startswith('bootsector'))
    meta=dict(retro_trans_dcp=1,**GAME,disc=1,source_version='original',target_version=ver,version=ver,source_tree_sha256=dcp.tree_hash(a['files']),
        target_tree_sha256=dcp.tree_hash(b['files']),bootsector_invariant_sha256=b['bootsector_invariant_sha256'],
        game_files=len([k for k in b['files'] if not k.lower().startswith('bootsector')]),engine='Universal Dreamcast Patcher 2.1.8',package_ids=ID)
    p=ready/('WN2Plus-English-%s.dcp'%ver);dcp.run('build',dict(source=str(src),target=str(dst),output=str(p)),stage/'build')
    with zipfile.ZipFile(p,'a') as z:z.comment=json.dumps(meta,separators=(',',':')).encode()
    assert dcp.inspect_patch(p)['metadata']==meta
    auto=dict(schema_version=1,format='DCP',**GAME,platform='Dreamcast',language='en',version=ver,minimum_app_version='0.5.20',source_commit=commit,package_ids=ID,
        patches=[dict(patch=p.name,bytes=p.stat().st_size,sha256=sha(p),edition='jp-disc1',metadata=meta,source_tracks=[dict(bytes=os.path.getsize(f),sha256=sha(f)) for f in t])])
    from retro_trans.dcp_automatic import validate_manifest;validate_manifest(auto)
    (ready/'DCP-AUTOMATIC.json').write_text(json.dumps(auto,indent=2)+'\n',newline='\n')
    (ready/'SOURCE-SHA256.txt').write_text(''.join('%s  %s\n'%(sha(f),f) for f in[cue]+t),newline='\n')
    shutil.copyfile(p,'work/output/'+p.name);print(len(diff),'game files changed of',meta['game_files']);print(p.name,p.stat().st_size,sha(p));print(diff)
if __name__=='__main__':main(*sys.argv[1:4])
