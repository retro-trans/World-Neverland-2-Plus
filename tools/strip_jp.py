"""Write copies of the working translation that hold no Japanese script text, for git.  Run before every commit.
strip_jp.py        : write work/translation/en/public/*.en.json
strip_jp.py restore: the way back, for a fresh clone: make the working files from public/ (needs the extracted disc);
                     add --force to replace working files that already exist
strip_jp.py check  : fail if a file git would commit holds a run of Japanese longer than a name (needs git)"""
import sys,os,json,glob,re,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(os.path.dirname(HERE))
TR='work/translation/en/';OUT=TR+'public/';JP=re.compile('[\u3041-\u30ff\u4e00-\u9fff]')
def tsv(f):return dict(l.rstrip('\r\n').split('\t',1) for l in open(f,encoding='utf-8') if '\t' in l and l[0]!='#')
def write():
    os.makedirs(OUT,exist_ok=True)
    data={'strings':json.load(open(TR+'strings.json',encoding='utf-8')),'overrides':json.load(open(TR+'overrides.json',encoding='utf-8')),'speech':tsv(TR+'speech.tsv')}
    for f in glob.glob(TR+'pages/*.txt'):data['pages_'+os.path.basename(f)[:-4]]=open(f,encoding='utf-8').read().split('\n')
    for f in('labels','movies'):data[f]=[l.rstrip('\n') for l in open(TR+f+'.tsv',encoding='utf-8')]
    # names: English by position in the game's two tables, and the few pairs that are not in them
    import names_tables
    nm=json.load(open(TR+'names.json',encoding='utf-8'));N=names_tables.read();E={k:[nm.get(x,'') for x in v] for k,v in N.items()}
    tab=set().union(*N.values());E['other']={k:v for k,v in nm.items() if k not in tab}
    json.dump(E,open(OUT+'names.en.json','w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=0);print('names          %5d family, %d given, %d other'%tuple(map(len,E.values())))
    for n,d in data.items():
        bad=0
        def clean(t):
            nonlocal bad
            m=re.sub('[\u3041-\u30ff\u4e00-\u9fff]+','#',t);bad+=m!=t;return m
        d={k:clean(v) for k,v in d.items()} if isinstance(d,dict) else [clean(x) for x in d]
        json.dump(d,open(OUT+n+'.en.json','w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=0);print('%-14s %5d rows, %d with Japanese replaced'%(n,len(d),bad))
def restore():
    if os.path.exists(TR+'strings.json') and '--force' not in sys.argv:return print('working files exist; add --force to replace them with the ones from public/') or 1
    L=lambda n:json.load(open(OUT+n+'.en.json',encoding='utf-8'))
    def put(f,s):os.makedirs(os.path.dirname(TR+f),exist_ok=True);open(TR+f,'w',encoding='utf-8',newline='\n').write(s)
    for f in glob.glob(TR+'batches/*.tsv'):os.remove(f)
    jp={r['id']:r['jp'] for r in json.load(open('work/source/strings.json',encoding='utf-8'))}
    put('batches/all.tsv',''.join('%s\t%s\n'%(k,jp[k] if v=='#' else v) for k,v in L('strings').items()))     # '#' = left as on the disc
    put('overrides.json',json.dumps(L('overrides'),ensure_ascii=False,indent=0)+'\n')
    put('speech.tsv',''.join('%s\t%s\n'%x for x in L('speech').items()))
    for f in glob.glob(OUT+'pages_*.en.json'):n=os.path.basename(f)[:-8];put('pages/%s.txt'%n[6:],'\n'.join(L(n)))
    for n in('labels','movies'):put(n+'.tsv','\n'.join(L(n))+'\n')
    import names_tables;E=L('names');N=names_tables.read()
    nm={j:e for k in N for j,e in zip(N[k],E[k]) if e};nm.update(E['other']);put('names.json',json.dumps(nm,ensure_ascii=False,indent=0))
    if subprocess.run([sys.executable,os.path.join(HERE,'merge.py')],stdout=subprocess.DEVNULL).returncode:return print('merge.py failed') or 1
    print('working files made; now run build.py')
def check():
    fs=subprocess.run(['git','ls-files','-co','--exclude-standard'],capture_output=True,text=True,encoding='utf-8').stdout.split('\n');bad=0
    for f in fs:
        if not os.path.isfile(f) or os.path.getsize(f)>3e6:continue
        try:t=open(f,encoding='utf-8').read()
        except UnicodeDecodeError:continue
        r=[l for l in t.split('\n') if len(JP.findall(l))>24 and not re.search('アイウエオ|あいうえお',l)]      # kana tables are fine
        if r and 'glossary' not in f:bad+=1;print(f,len(r),'long Japanese lines')
    print('files checked',len(fs),'with script text',bad);return bad
if __name__=='__main__':sys.exit(bool(check()) if 'check' in sys.argv else restore() if 'restore' in sys.argv else write())
