import json,glob,os,re,sys,unicodedata
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STOP={'a','an','the','on','of','towards','toward','for','in','to','and','is','are','can','how','what','do','yet','when','with','via','sok','its'}
def asc(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def esc(s):
    s=s.replace('\\','').replace('&','\\&').replace('%','\\%').replace('_','\\_').replace('#','\\#').replace('$','\\$')
    return s
seen={};out=[];keymap={}
files=sorted(glob.glob(os.path.join(ROOT,'research','screen_*.json')))
for f in files:
    for p in json.load(open(f)):
        t=p['title']; tk=re.sub(r'[^a-z0-9]','',t.lower())[:50]
        if tk in seen: continue
        au=asc(p.get('authors','Anon')).replace(' et al.','').replace(' et al','').strip()
        au=re.sub(r'\s*\([^)]*\)','',au).strip()
        last=re.sub(r'[^A-Za-z]','',au.split(',')[0].split(' and ')[0].split()[-1] if au else 'anon').lower()
        w=[x for x in re.findall(r'[A-Za-z0-9]+',asc(t).lower()) if x not in STOP]
        key=f"{last}{p['year']}{w[0] if w else ''}"
        while key in keymap.values(): key+='b'
        seen[tk]=key; keymap[t]=key
        venue=p.get('venue','')
        venue=re.sub(r'(\(\w[^()]*?)\s+'+str(p['year'])+r'\)\s*$',r'\1)',venue); venue=re.sub(r'[\s,]+'+str(p['year'])+r'\s*$','',venue).strip()
        venue=re.sub(r'\s*\(arXiv \d{4}\)\s*$','',venue)
        auth=au+(' and others' if 'et al' in p.get('authors','') else '')
        url=p.get('link','')
        doi=''
        m=re.search(r'doi\.org/(10\.[^\s]+)',url)
        if m: doi=m.group(1)
        e=[f"@misc{{{key},",f"  title = {{{{{esc(t)}}}}},",f"  author = {{{esc(auth)}}},",f"  howpublished = {{{esc(venue)}}},",f"  year = {{{p['year']}}},"]
        if doi: e.append(f"  doi = {{{doi}}},")
        e.append(f"  url = {{{url}}}"); e.append("}")
        out.append("\n".join(e))
open(os.path.join(ROOT,'proposal','screened.bib'),'w').write("\n\n".join(out)+"\n")
json.dump(keymap,open(os.path.join(ROOT,'research','bibkeys.json'),'w'),indent=1)
for t,k in keymap.items(): print(k,'|',t[:70])
