import pyarrow.parquet as pq, pyarrow.compute as pc, json, glob, collections, gzip, csv, os
D='/workspace/gb14_release'; O=D+'/newfinal'
p=pq.ParquetFile(O+'/labels.parquet'); S=collections.Counter(); T=collections.Counter(); CF=collections.Counter(); M=collections.Counter()
for g in range(p.metadata.num_row_groups):
    t=p.read_row_group(g, columns=['topic','conf','model','actor_country','entities','subtype','alt','title'])
    S['rows']+=t.num_rows
    for col,cnt in (('topic',T),('conf',CF),('model',M)):
        for x in pc.value_counts(t.column(col)).to_pylist(): cnt[x['values']]+=x['counts']
    for c,k in (('actor_country','relational'),('entities','with_entities'),('subtype','with_subtype'),('alt','with_alt')):
        S[k]+=t.num_rows-(pc.sum(pc.equal(t.column(c),'')).as_py() or 0)
    tt=t.column('title'); S['title_null']+=tt.null_count; S['title_empty']+=pc.sum(pc.equal(pc.fill_null(tt,''),'')).as_py()-tt.null_count
st=[json.load(open(f)) for f in sorted(glob.glob(D+'/work/stat_rg_*.json'))]
F={'rows_before':sum(x['rows'] for x in st),'kept':sum(x['kept'] for x in st),'dropped':sum(x['dropped'] for x in st),
   'recovered_titles_applied_to_rows':sum(x['recovered_titles_in_rows'] for x in st),'recovered_titles_in_kept_rows':sum(x['recovered_titles_kept'] for x in st)}
for k in ('rules','kept_overrides','dropped_topics'):
    c=collections.Counter()
    for x in st: c.update(x[k])
    F[k]=dict(c.most_common())
kt=collections.Counter()
for x in st: kt.update(x['kept_topics'])
F['kept_topics_from_stats']=dict(kt.most_common())
sizes={os.path.basename(f):os.path.getsize(f) for f in sorted(glob.glob(O+'/labels_*.csv.gz'))}
res={'rows':S['rows'],'topic':dict(T.most_common()),'conf':dict(CF),'model':dict(M),'relational':S['relational'],'with_entities':S['with_entities'],'with_subtype':S['with_subtype'],'with_alt':S['with_alt'],
     'title_null':S['title_null'],'title_empty':S['title_empty'],'title_missing':S['title_null']+S['title_empty'],'filter':F,'shards':sizes}
json.dump(res,open(D+'/final_stats.json','w'),indent=1); print(json.dumps(res,indent=1))
