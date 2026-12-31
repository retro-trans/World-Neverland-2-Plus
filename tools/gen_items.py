"""Item descriptions: name (from batch 03) + effect template -> batches/04_items.tsv"""
import json,re,sys
sys.path.insert(0,'tools');import merge
R=json.load(open('work/source/strings.json',encoding='utf-8'));en=merge.load();N={r['jp']:en[r['id']] for r in R if r['id'] in en}
N['ラムサラ']='Ramsala';N['ドラゴンドロップ']='Dragon Drop'
T=dict(l.rstrip('\n').split('\t') for l in open('work/translation/en/item_templates.tsv',encoding='utf-8'));o=[];miss=set()
for r in R:
    m=re.match('&1これは、?&2(.+?)&1(.*)$',r['jp'])
    if m:
        if m[1] not in N:miss.add((r['id'],m[1]));continue
        o.append('%s\t&1&2%s&1&a%s'%(r['id'],N[m[1]],T[m[2]]))
open('work/translation/en/batches/04_items.tsv','w',encoding='utf-8').write('\n'.join(o)+'\n');print(len(o),'items; names missing:',miss)
