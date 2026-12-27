"""Bounded public source lookup. Never forward the whole goal or secrets."""
from __future__ import annotations
import json,re,html
from urllib.parse import urlencode,quote
from urllib.request import Request,urlopen
from urllib.error import URLError,HTTPError
from engine import string

KINDS={'background','papers'}
def validate_query(query,kind):
    query=string(query,160)
    if kind not in KINDS:raise ValueError('Choose background sources or research papers')
    if len(query)<3 or any(ord(c)<32 for c in query) or '@' in query or re.search(r'\d{7,}',query) or 'http:' in query.lower() or 'https:' in query.lower():raise ValueError('Use a short public research topic only, without private details or links')
    return query

def _get(url,open_fn):
    req=Request(url,headers={'User-Agent':'KARYA/1.0 (educational hackathon; github.com/aadivsaaho/karya-agent)','Accept':'application/json'})
    try:
        with open_fn(req,timeout=8) as response:raw=response.read(160001)
        if len(raw)>160000:raise ValueError('Source response too large')
        data=json.loads(raw)
        if not isinstance(data,dict):raise ValueError("Invalid source response")
        return data
    except (HTTPError,URLError,TimeoutError,OSError,ValueError,TypeError):raise ValueError('Public source lookup unavailable. Try planning without sources; no AI call was made.') from None

def _plain(v,n):
    if not isinstance(v,str):return ''
    return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',v)).split())[:n]

def lookup(query,kind,open_fn=urlopen):
    query=validate_query(query,kind);out=[]
    if kind=='background':
        # Obtain actual MediaWiki page IDs and titles, not arbitrary URL fetches.
        data=_get('https://en.wikipedia.org/w/api.php?'+urlencode({'action':'query','list':'search','srsearch':query,'srlimit':3,'format':'json','srprop':'snippet'}),open_fn)
        group=data.get('query',{});rows=group.get('search',[]) if isinstance(group,dict) else [];rows=rows if isinstance(rows,list) else []
        for row in rows[:3]:
            if not isinstance(row,dict) or type(row.get('pageid')) is not int or row['pageid']<1:continue
            title=_plain(row.get('title'),120);snippet=_plain(row.get('snippet'),220)
            if title:out.append({'title':title,'url':'https://en.wikipedia.org/?curid='+str(row['pageid']),'summary':snippet,'source':'Wikipedia background','kind':'background'})
    else:
        data=_get('https://api.crossref.org/works?'+urlencode({'query.bibliographic':query,'rows':3,'select':'DOI,title,published,container-title'}),open_fn)
        group=data.get('message',{});rows=group.get('items',[]) if isinstance(group,dict) else [];rows=rows if isinstance(rows,list) else []
        for row in rows[:3]:
            if not isinstance(row,dict):continue
            doi=row.get('DOI','');titles=row.get('title',[])
            if not isinstance(doi,str) or not re.fullmatch(r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+',doi) or not isinstance(titles,list) or not titles:continue
            title=_plain(titles[0],160);journal=row.get('container-title',[]);journal=_plain(journal[0],100) if isinstance(journal,list) and journal else ''
            if title:out.append({'title':title,'url':'https://doi.org/'+quote(doi,safe='/().;-_'),'summary':journal,'source':'Crossref publication metadata','kind':'papers'})
    if not out:raise ValueError('No public sources found. Try a more specific topic or create a plan without sources.')
    return out
