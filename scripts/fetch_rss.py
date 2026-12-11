#!/usr/bin/env python3
# Fetch RSS feeds (metadata only), honoring robots.txt for each feed URL.
import urllib.request, urllib.robotparser, urllib.parse, json, re, time, html
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
BASE='/workspace/news_geo_90d'
UA='news-geo-research/1.0'
def get(u,t=30):
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t) as r: return r.read()
rp_cache={}
def allowed(u):
    p=urllib.parse.urlparse(u); root=f'{p.scheme}://{p.netloc}'
    if root not in rp_cache:
        rp=urllib.robotparser.RobotFileParser()
        try:
            req=urllib.request.Request(root+'/robots.txt',headers={'User-Agent':UA})
            with urllib.request.urlopen(req,timeout=20) as r: rp.parse(r.read().decode('utf-8','replace').splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401,403): rp.disallow_all=True
            else: rp.allow_all=True
        except Exception: rp.allow_all=True
        rp_cache[root]=rp
    return rp_cache[root].can_fetch(UA,u)
def txt(el,names):
    for n in names:
        x=el.find(n)
        if x is not None and (x.text or x.get('href')): return (x.text or x.get('href')).strip()
    return None
def strip(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s or ''))).strip()[:400] if s else None
def pdate(s):
    if not s: return None
    try: d=parsedate_to_datetime(s)
    except Exception:
        try: d=datetime.fromisoformat(s.replace('Z','+00:00'))
        except Exception: return None
    if d.tzinfo is None: d=d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc).strftime('%Y%m%d%H%M%S')
def one(line):
    region,name,url=line
    rec={'region':region,'feed':name,'url':url}
    try:
        if not allowed(url): rec['status']='robots_disallow'; return rec,[]
        data=get(url)
        root=ET.fromstring(data)
        items=[e for e in root.iter() if e.tag.split('}')[-1] in ('item','entry')]
        out=[]
        for it in items:
            g=lambda names: txt(it,names)
            ch={c.tag.split('}')[-1]:c for c in it}
            link=None
            if 'link' in ch: link=(ch['link'].text or ch['link'].get('href') or '').strip()
            title=strip(ch['title'].text) if 'title' in ch else None
            desc=None
            for k in ('description','summary'):
                if k in ch: desc=strip(ch[k].text); break
            dt=None
            for k in ('pubDate','published','updated','date'):
                if k in ch: dt=pdate((ch[k].text or '').strip()); break
            if link: out.append({'url':link,'title':title,'desc':desc,'published_utc':dt,'feed':name,'feed_region':region,'source_domain':urllib.parse.urlparse(link).netloc.replace('www.','')})
        rec['status']='ok'; rec['items']=len(out); return rec,out
    except Exception as e:
        rec['status']='error '+repr(e)[:120]; return rec,[]
if __name__=='__main__':
    lines=[l.strip().split('|') for l in open(f'{BASE}/meta/rss_feeds.txt') if l.strip() and not l.startswith('#')]
    with ThreadPoolExecutor(12) as ex: res=list(ex.map(one,lines))
    stamp=time.strftime('%Y%m%d%H%M')
    with open(f'{BASE}/rss/items_{stamp}.jsonl','w') as f:
        for rec,items in res:
            for it in items: f.write(json.dumps(it)+'\n')
    with open(f'{BASE}/rss/feeds_status_{stamp}.json','w') as f: json.dump([r for r,_ in res],f,indent=1)
    from collections import Counter
    print(Counter(r['status'].split(' ')[0] for r,_ in res), sum(len(i) for _,i in res))
    for r,_ in res:
        if r['status']!='ok': print(r['feed'],r['status'])
