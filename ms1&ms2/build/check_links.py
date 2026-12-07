import json,glob,os,re,concurrent.futures as cf,urllib.request,ssl
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
urls=set()
for f in glob.glob(os.path.join(ROOT,'research','screen_*.json')):
    for p in json.load(open(f)):
        for u in (p.get('link'),p.get('github_repo')):
            if u and u.startswith('http'): urls.add(u)
ctx=ssl.create_default_context()
def chk(u):
    try:
        r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (research link checker)'},method='GET')
        with urllib.request.urlopen(r,timeout=25,context=ctx) as resp: return u,resp.status
    except urllib.error.HTTPError as e: return u,e.code
    except Exception as e: return u,type(e).__name__
with cf.ThreadPoolExecutor(16) as ex: res=list(ex.map(chk,sorted(urls)))
bad=[(u,s) for u,s in res if s!=200]
print(len(res),'checked;',len(bad),'non-200')
for u,s in bad: print(s,u)
