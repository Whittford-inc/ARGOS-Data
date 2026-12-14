# Stage A: per row group: merge recovered titles, apply sports/fashion/entertainment filter (live_filter.classify), write kept rows + dropped audit.
import os, sys, json, csv, time, collections
sys.path.insert(0,'/workspace/news_geo_90d/live')
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
import live_filter as LF
D='/workspace/gb14_release'; W=D+'/work'; os.makedirs(W,exist_ok=True)
L='/workspace/news_geo_90d/labels/final/labels.parquet'; A='/workspace/news_geo_90d/articles_90d.parquet'
TITLES=D+'/fetched_titles_full.csv'
KEEP_TOPICS={'cyber','terrorism','war_conflict','protest','crime','disaster','geopolitics','migration'}  # labelled-topic threat keep-override (headlines in non-English languages are missed by the English threat regex)
ENT={}; TMAP={}
def load_aux():
    import glob
    for f in sorted(glob.glob(D+'/ent_scores_gkg_*.parquet')):
        t=pq.read_table(f)
        for u,e in zip(t.column('url').to_pylist(), t.column('ent').to_pylist()):
            ENT[u]=ENT.get(u,0)+e
    if os.path.exists(TITLES):
        csv.field_size_limit(10**9)
        for r in csv.DictReader(open(TITLES, newline='', encoding='utf-8')): TMAP[r['url']]=r['title']
def process_rg(g, limit=0):
    out=W+'/kept_rg_%03d.parquet'%g
    if os.path.exists(out) and not limit: return json.load(open(W+'/stat_rg_%03d.json'%g))
    l=pq.ParquetFile(L).read_row_group(g); a=pq.ParquetFile(A).read_row_group(g, columns=['url','categories'])
    if limit: l=l.slice(0,limit); a=a.slice(0,limit)
    assert l.column('url').equals(a.column('url')), 'url misalignment rg %d'%g
    urls=l.column('url').to_pylist(); titles=l.column('title').to_pylist(); cats=a.column('categories').to_pylist(); ids=l.column('id').to_pylist(); topics=l.column('topic').to_pylist()
    n=len(urls); keep=[]; newtitle=[None]*n; rec=0; drops=[]; rule_ct=collections.Counter(); keep_ct=collections.Counter()
    for i in range(n):
        t=titles[i]
        if not t or not t.strip():
            nt=TMAP.get(urls[i])
            if nt: newtitle[i]=nt; t=nt; rec+=1
        e=ENT.get(urls[i]); rt=('TAX_FNCACT_SINGER:%d'%e) if e else None
        drop,rule,kr=LF.classify(urls[i], t or '', cats[i] or '', rt)
        if drop and topics[i] in KEEP_TOPICS: drop=False; kr='threat_label'
        if rule: (rule_ct if drop else keep_ct)[rule if drop else rule+' (kept: '+kr+')']+=1
        if drop: drops.append((ids[i],urls[i],t or '',rule,topics[i])); continue
        keep.append(i)
    # apply title fill
    tcol=l.column('title').to_pylist()
    for i in range(n):
        if newtitle[i]: tcol[i]=newtitle[i]
    l=l.set_column(l.schema.get_field_index('title'),'title',pa.array(tcol,pa.string()))
    k=l.take(pa.array(keep,pa.int64()))
    tc=collections.Counter(k.column('topic').to_pylist()); dtc=collections.Counter(d[4] for d in drops)
    st={'rg':g,'rows':n,'kept':len(keep),'dropped':len(drops),'recovered_titles_in_rows':rec,
        'recovered_titles_kept':sum(1 for i in keep if newtitle[i]),'rules':dict(rule_ct),'kept_overrides':dict(keep_ct),'kept_topics':dict(tc),'dropped_topics':dict(dtc),
        'kept_missing_title':sum(1 for i in keep if not tcol[i] or not tcol[i].strip())}
    if limit: return st, drops[:5]
    pq.write_table(k, out+'.tmp', compression='zstd'); os.replace(out+'.tmp', out)
    with open(W+'/dropped_rg_%03d.csv'%g,'w',newline='') as f:
        w=csv.writer(f); w.writerows([(d[0],d[1],d[2].replace('\n',' '),d[3]) for d in drops])
    json.dump(st, open(W+'/stat_rg_%03d.json'%g,'w'))
    return st
def _w(g): 
    return process_rg(g)
if __name__=='__main__':
    load_aux(); print('ent',len(ENT),'titles',len(TMAP),flush=True)
    if sys.argv[1]=='test':
        t0=time.time(); st,dr=process_rg(int(sys.argv[2]), limit=int(sys.argv[3])); print(json.dumps(st)); print(dr); print('sec',time.time()-t0)
    else:
        from multiprocessing import Pool
        procs=int(sys.argv[2]) if len(sys.argv)>2 else 3
        with Pool(procs) as p:
            for st in p.imap_unordered(_w, range(100)): print('rg',st['rg'],st['kept'],'/',st['rows'],flush=True)
        print('STAGE_A_DONE',flush=True)
