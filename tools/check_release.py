"""Apply the patch from package.py to the original disc through Retro Trans and check every file.
check_release.py WORKFOLDER auto-gdi|auto-cue|manual-gdi    one route; each needs about 6 GB and may run beside the others
check_release.py WORKFOLDER live                            the same through the public catalog and the published download
check_release.py WORKFOLDER finish                          write VALIDATION.json and SHA256SUMS.txt from the results"""
import sys,os,glob,json,hashlib,shutil
from pathlib import Path
sys.path.insert(0,os.environ.get('RETRO_TRANS','../retro-trans-tools'))
from retro_trans import dcp,dcp_automatic,__version__
from retro_trans.catalog import Catalog,recognize,refresh_catalog
REPO='retro-trans/World-Neverland-2-Plus';NEED=('auto-gdi','auto-cue','manual-gdi');sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(stage,mode):
    os.chdir(Path(__file__).resolve().parent.parent);stage=Path(stage).resolve();ready=stage/'ready';raw=(ready/'DCP-AUTOMATIC.json').read_bytes()
    man=json.loads(raw);row=man['patches'][0];m=row['metadata'];ver=man['version'];patch=ready/row['patch'];cue=Path(glob.glob('*.cue')[0]).resolve()
    if mode=='finish':
        R={k:json.loads((stage/(k+'.json')).read_text()) for k in NEED};assert {r['patch_sha256'] for r in R.values()}=={sha(patch)}=={row['sha256']}
        v=dict(version=ver,client=__version__,source='Japan T5303M V1.001',patch_sha256=row['sha256'],verified_game_tree_sha256=m['target_tree_sha256'],
            bootsector_invariant_sha256=m['bootsector_invariant_sha256'],game_files=m['game_files'],routes=list(R.values()))
        (ready/'VALIDATION.json').write_text(json.dumps(v,indent=2)+'\n',newline='\n')
        fs=sorted(p for p in ready.iterdir() if p.name!='SHA256SUMS.txt');(ready/'SHA256SUMS.txt').write_text(''.join('%s  %s\n'%(sha(p),p.name) for p in fs),newline='\n')
        return print(*[p.name for p in fs],sep='\n')
    out=stage/mode;cache=stage/(mode+'-cache');cache.mkdir();fmt='CUE/BIN' if mode=='auto-cue' else 'GDI'
    if mode=='manual-gdi':src=stage/'clean/disc.gdi';proof=dcp.apply(src,patch,out,format=fmt);route='DCP tab engine, GDI to GDI'
    else:
        src=cue
        if mode=='live':cat=refresh_catalog(cache=cache)
        else:
            data=json.loads((Path(dcp.__file__).parent/'resources/catalog.json').read_text(encoding='utf-8'))
            url='https://github.com/%s/releases/download/v%s/'%(REPO,ver)
            data.setdefault('dcp_releases',[]).append(dict(repo=REPO,tag='v'+ver,manifest=man,prerelease=False,manifest_sha256=hashlib.sha256(raw).hexdigest(),assets={row['patch']:url+row['patch']}))
            cat=Catalog(data);(cache/'dcp').mkdir();shutil.copyfile(patch,cache/'dcp'/(row['sha256']+'.download'))
        n=recognize(src,cat);assert len(n)==1,n;plan=cat.plan(n[0]);assert plan.version==ver and plan.profile['row']==row;print(n[0].label)
        proof=dcp_automatic.apply(plan,out,format=fmt,cache=cache);route='Automatic, CUE/BIN to '+fmt+('' if mode=='live' else ', staged catalog and local download')
    assert proof['release_metadata_verified'] and proof['audio_tracks_preserved'] and proof['verified_game_tree_sha256']==m['target_tree_sha256'] and proof['bootsector_invariant_sha256']==m['bootsector_invariant_sha256']
    (stage/(mode+'.json')).write_text(json.dumps(dict(route=route,patch_sha256=sha(patch),output_files=proof['output_files']),indent=2)+'\n');print('PASS',mode,len(proof['output_files']),'files')
if __name__=='__main__':main(*sys.argv[1:3])
