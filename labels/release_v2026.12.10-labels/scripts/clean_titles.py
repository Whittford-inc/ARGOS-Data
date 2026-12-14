# Clean fetched page titles and reject generic ones.
import json, csv, re, html, collections, random
from urllib.parse import urlsplit
D='/workspace/gb14_release'
rows=[json.loads(l) for l in open(D+'/fetch_full_ckpt.jsonl')]
by_url={}
for r in rows: by_url[r['url']]=r
rows=list(by_url.values())
import pyarrow.parquet as pq
allurls=[r['url'] for r in pq.read_table(D+'/missing_titles.parquet', columns=['url']).to_pylist()]
assert len(allurls)==90721
missing_ck=[u for u in allurls if u not in by_url]
print('checkpoint rows', len(rows), 'not in checkpoint', len(missing_ck))

dom=lambda u: urlsplit(u).netloc.lower()
def norm(s): return re.sub(r'\s+',' ', html.unescape(s or '')).strip()
ok=[dict(r, t=norm(r['title'])) for r in rows if r['status']=='ok']
# separator = one of | - – — » · ¦ • / @ with optional spaces, or _ preceded by space, or :: 
SEPRE=re.compile(r'(\s\|\s|\s-\s|\s–\s|\s—\s|\s»\s|\s·\s|\s¦\s|\s•\s|\s/\s|\s@\s|\s_|_(?=\S)|\s::\s|(?<=\S)\|(?=\S)|(?<=\S)-(?=[^\s\d])|\s-(?=[^\s\d]))')
def tail_candidates(t):
    # substrings from each separator start to the end
    return [t[m.start():] for m in SEPRE.finditer(t) if t[:m.start()].strip()]
tails=collections.defaultdict(collections.Counter); dcount=collections.Counter()
for r in ok:
    d=dom(r['url']); dcount[d]+=1
    for c in set(x.lower() for x in tail_candidates(r['t'])): tails[d][c]+=1
dom_suffix={}
for d,c in tails.items():
    good=[(len(s),s,n) for s,n in c.items() if n>=3 and n>=0.3*dcount[d]]
    if good:
        good.sort(reverse=True); dom_suffix[d]=good[0][1]
def strip_suffix(t, d):
    suf=dom_suffix.get(d)
    if suf and t.lower().endswith(suf) and t[:len(t)-len(suf)].strip():
        return t[:len(t)-len(suf)], True
    return t, False

def site_key(d):
    d=d.split(':')[0]
    d=re.sub(r'^(www\d?|m|en|news)\.','',d)
    return d.split('.')[0].lower()
cleaned=[]; stripped=0
for r in ok:
    t,did=strip_suffix(r['t'], dom(r['url']))
    # second pass: drop trailing segments (<=60 chars) that name the site, e.g. " / Newslab.Ru", " | Expressen"
    key=re.sub(r'[^\w]','',site_key(dom(r['url'])))
    if len(key)>=3:
        while True:
            cands=[m for m in SEPRE.finditer(t) if t[:m.start()].strip()]
            if not cands: break
            m=cands[-1]; seg=t[m.end():]
            if len(seg)<=60 and key in re.sub(r'[^\w]','',seg.lower()) and t[:m.start()].strip():
                t=t[:m.start()]; did=True
            else: break
    t=t.strip(' \t|-\u2013\u2014/').strip()
    stripped+=did
    cleaned.append({'url':r['url'],'dom':dom(r['url']),'raw':r['t'],'title':t})

# generic detection
HOME={'home','homepage','home page','inicio','accueil','startseite','главная','首页','首頁'}
share=collections.Counter((c['dom'], c['title'].lower()) for c in cleaned)
reasons=collections.Counter(); accepted=[]; rejected=[]
for c in cleaned:
    t=c['title']; tl=t.lower(); d=c['dom']; why=None
    sk=site_key(d)
    bare=re.sub(r'[^\w]','',tl)
    if len(t)<8: why='too_short'
    elif share[(d,tl)]>=3: why='shared_by_3plus_urls_same_domain'
    elif tl in HOME or bare==re.sub(r'[^\w]','',d.split(':')[0].lower()) or (len(sk)>=3 and bare==sk) or (dom_suffix.get(d) and tl==dom_suffix[d]): why='site_name_or_home'
    if why: reasons[why]+=1; rejected.append(dict(c, reason=why))
    else: accepted.append(c)

with open(D+'/fetched_titles_full.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['url','title','source'])
    for c in accepted: w.writerow([c['url'], c['title'], 'page_fetch'])
with open(D+'/fetched_titles_rejected_generic.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['url','title','raw_title','reason'])
    for c in rejected: w.writerow([c['url'], c['title'], c['raw'], c['reason']])
fail=collections.Counter(r['status'] for r in rows if r['status']!='ok')
skipped=collections.Counter(urlsplit(u).netloc.lower() for u in missing_ck)
if missing_ck: fail['skipped_crawl_delay']=len(missing_ck)
faildom=collections.defaultdict(collections.Counter)
faildom['skipped_crawl_delay']=skipped
for r in rows:
    if r['status']!='ok': faildom[r['status']][dom(r['url'])]+=1
with open(D+'/fetch_failure_breakdown.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['reason','domain','rows'])
    for st,c in fail.most_common():
        for d,n in faildom[st].most_common(): w.writerow([st,d,n])
summ={'input_rows':len(allurls),'processed':len(rows),'fetched_ok':len(ok),'suffix_stripped':stripped,
      'accepted':len(accepted),'rejected_generic':len(rejected),'rejected_by_reason':dict(reasons),
      'failed':sum(fail.values()),'failed_by_reason':dict(fail.most_common()),
      'still_missing':len(allurls)-len(accepted),
      'top_domain_suffixes':{d:s for d,s in sorted(dom_suffix.items(), key=lambda x:-dcount[x[0]])[:60]}}
json.dump(summ, open(D+'/fetch_clean_summary.json','w'), indent=1, ensure_ascii=False)
print(json.dumps(summ, indent=1, ensure_ascii=False))
