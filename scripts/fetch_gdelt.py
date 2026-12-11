#!/usr/bin/env python3
# Stream-process GDELT 2.0 GKG + Events export files into slim per-file parquet parts. Resumable.
import sys, os, io, zipfile, urllib.request, re, time, traceback
from multiprocessing import Pool
import pyarrow as pa, pyarrow.parquet as pq
BASE='/workspace/news_geo_90d'
START='20260911040000'; END='20261211045959'
TITLE_RE=re.compile(r'<PAGE_TITLE>(.*?)</PAGE_TITLE>', re.S)

_conn=[None]
import http.client
def fetch(url):
    path=url.split('data.gdeltproject.org',1)[1]
    for i in range(8):
        try:
            if _conn[0] is None: _conn[0]=http.client.HTTPSConnection('data.gdeltproject.org', timeout=25)
            _conn[0].request('GET', path, headers={'User-Agent':'news-geo-research/1.0','Connection':'keep-alive'})
            r=_conn[0].getresponse(); body=r.read()
            if r.status==404: return None
            if r.status!=200: raise RuntimeError('status %d'%r.status)
            return body
        except Exception as e:
            try: _conn[0].close()
            except Exception: pass
            _conn[0]=None
            time.sleep(min(30,2*(i+1)))
    raise RuntimeError('fetch failed '+url)

def lines_of(data):
    z=zipfile.ZipFile(io.BytesIO(data))
    raw=z.read(z.namelist()[0])
    return raw.decode('utf-8','replace').split('\n')

def do_gkg(url, lang_set, ts, out):
    data=fetch(url)
    if data is None: return ('missing',url)
    cols={k:[] for k in ['url','title','published_utc','source_domain','lang','locs','themes','tone']}
    for ln in lines_of(data):
        f=ln.split('\t')
        if len(f)<27: continue
        if f[2]!='1': continue  # web articles only
        u=f[4]
        if not u.startswith('http'): continue
        locs=f[10]
        if not locs: 
            # keep V1 fallback
            v1=f[9]
            if v1:
                parts=[]
                for e in v1.split(';'):
                    p=e.split('#')
                    if len(p)>=7: parts.append('#'.join([p[0],p[1],p[2],p[3],'',p[4],p[5],p[6],'999999']))
                locs=';'.join(parts)
        th=f[8]
        tc={}
        if th:
            for e in th.split(';'):
                t=e.rsplit(',',1)[0]
                if t: tc[t]=tc.get(t,0)+1
        elif f[7]:
            for t in f[7].split(';'):
                if t: tc[t]=tc.get(t,0)+1
        tset=[f'{k}:{v}' for k,v in sorted(tc.items(), key=lambda kv:-kv[1])]
        m=TITLE_RE.search(f[26]) if f[26] else None
        lang='eng'
        if f[25]:
            mm=re.search(r'srclc:([a-z]{3})',f[25])
            if mm: lang=mm.group(1)
        cols['url'].append(u); cols['title'].append(m.group(1).strip() if m else None)
        cols['published_utc'].append(f[1]); cols['source_domain'].append(f[3])
        cols['lang'].append(lang); cols['locs'].append(locs); cols['themes'].append(';'.join(tset))
        cols['tone'].append(float(f[15].split(',')[0]) if f[15] else None)
    t=pa.table(cols)
    pq.write_table(t, out+'.tmp', compression='zstd'); os.replace(out+'.tmp', out)
    return ('ok',len(cols['url']))

def do_exp(url, lang_set, ts, out):
    data=fetch(url)
    if data is None: return ('missing',url)
    cols={k:[] for k in ['url','root','quad','geo_type','geo_name','geo_cc','geo_adm1','lat','lon','a1cc','a2cc','dateadded']}
    for ln in lines_of(data):
        f=ln.split('\t')
        if len(f)<61: continue
        cols['url'].append(f[60]); cols['root'].append(f[28]); cols['quad'].append(f[29])
        cols['geo_type'].append(f[51]); cols['geo_name'].append(f[52]); cols['geo_cc'].append(f[53]); cols['geo_adm1'].append(f[54])
        cols['lat'].append(f[56]); cols['lon'].append(f[57]); cols['a1cc'].append(f[7]); cols['a2cc'].append(f[17]); cols['dateadded'].append(f[59])
    pq.write_table(pa.table(cols), out+'.tmp', compression='zstd'); os.replace(out+'.tmp', out)
    return ('ok',len(cols['url']))

def job(j):
    kind,lang_set,ts,url=j
    out=f'{BASE}/parts/{kind}_{lang_set}/{ts}.parquet'
    if os.path.exists(out): return ('skip',0)
    try:
        return (do_gkg if kind=='gkg' else do_exp)(url,lang_set,ts,out)
    except Exception as e:
        return ('err', url+' '+repr(e)[:200])

def build_jobs():
    jobs=[]
    for lang_set,fn in [('en','master.txt'),('tr','master-tr.txt')]:
        for ln in open(f'{BASE}/meta/{fn}'):
            p=ln.split()
            if len(p)<3: continue
            url=p[2]; name=url.rsplit('/',1)[1]; ts=name[:14]
            if not (START<=ts<=END): continue
            if '.gkg.csv.zip' in name: kind='gkg'
            elif '.export.CSV.zip' in name: kind='exp'
            else: continue
            jobs.append((kind,lang_set,ts,url))
    return jobs

if __name__=='__main__':
    jobs=build_jobs()
    for k in ['gkg_en','gkg_tr','exp_en','exp_tr']: os.makedirs(f'{BASE}/parts/{k}',exist_ok=True)
    # exports first (small), then gkg
    jobs.sort(key=lambda j:(j[0]!='exp', j[2]))
    print('jobs',len(jobs),flush=True)
    n=0; stats={}
    log=open(f'{BASE}/meta/download_log.txt','a')
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 8) as pool:
        for st,info in pool.imap_unordered(job,jobs,chunksize=4):
            n+=1; stats[st]=stats.get(st,0)+1
            if st in ('err','missing'): log.write(f'{st}\t{info}\n'); log.flush()
            if n%200==0: print(time.strftime('%H:%M:%S'),n,stats,flush=True)
    print('DONE',n,stats,flush=True)
