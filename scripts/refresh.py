"""Refresh the delimited profile block. No persistent API cache or dependencies."""
from collections import Counter
from datetime import date, timedelta
from html import escape
import json
import math
import os
from pathlib import Path
import re
import textwrap
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
USER = 'Arham-15'
START, END = '<!-- profile:start -->', '<!-- profile:end -->'
QUERY = """query {
 user(login:"Arham-15"){
  followers { totalCount }
  pinnedItems(first:6,types:[REPOSITORY]) {
   nodes { ... on Repository { id isPrivate isArchived nameWithOwner } }
  }
  contributionsCollection {
   totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions
   contributionCalendar {
    totalContributions weeks { contributionDays { date contributionCount } }
   }
  }
 }
}"""

def api(path):
    data = json.dumps({'query':QUERY}).encode() if path=='graphql' else None
    req = Request('https://api.github.com/'+path, data, headers={
        'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],
        'Content-Type':'application/json','Accept':'application/vnd.github+json'})
    with urlopen(req,timeout=35) as response:
        return json.load(response)

def fetch():
    result = api('graphql')
    if result.get('errors'):
        raise ValueError('Incomplete GraphQL response')
    user = result['data']['user']
    repos = []
    page = 1
    while True:
        batch = api(f'users/{USER}/repos?type=owner&per_page=100&page={page}')
        repos.extend(r for r in batch if not r['private'])
        if len(batch)<100:
            break
        page += 1
    if not repos or len({r['id'] for r in repos})!=len(repos):
        raise ValueError('Repository pagination changed')
    pins=[]
    for pin in user['pinnedItems']['nodes']:
        if pin['isPrivate'] or pin['isArchived']:
            continue
        match = next((r for r in repos if r['node_id']==pin['id']),None)
        if match is None:
            match=api('repos/'+pin['nameWithOwner'])
        if not match['private']:
            pins.append(match)
    c=user['contributionsCollection']
    calendar=c['contributionCalendar']
    days={d['date']:d['contributionCount'] for w in calendar['weeks'] for d in w['contributionDays']}
    if sum(days.values())!=calendar['totalContributions']:
        raise ValueError('Calendar total mismatch')
    return repos,pins,days,user['followers']['totalCount'],[
        c['totalCommitContributions'],c['totalPullRequestContributions'],c['totalPullRequestReviewContributions']]

def select(repos,pins):
    seen=set()
    for label,source in [('PINNED',pins),('NEW',sorted(repos,key=lambda r:r['created_at'],reverse=True))]:
        count=0
        for r in source:
            if r['archived'] or r['private'] or r['id'] in seen or r['full_name'].lower()==f'{USER}/{USER}'.lower():
                continue
            seen.add(r['id'])
            yield label,r
            count+=1
            if label=='NEW' and count==2:
                break

def streaks(days):
    series=sorted(days.items())
    if len(series)<365 or any(date.fromisoformat(b[0])-date.fromisoformat(a[0])!=timedelta(days=1)
                             for a,b in zip(series,series[1:])):
        raise ValueError('Incomplete calendar')
    best=run=0
    for i,(_,n) in enumerate(series):
        if n:
            run+=1
        elif i<len(series)-1:
            run=0
        best=max(run,best)
    return run,best

green='#6af5b0'
grey='#b3c1bb'

def txt(x,y,s,size=20,color=grey,weight=400,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(str(s))}</text>'

def panel(height,title,body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" font-family="Arial, sans-serif">
<title>{escape(title)}</title><rect width="1000" height="{height}" rx="18" fill="#090e0c"/>
{body}</svg>"""

# Stable repository IDs retain copy across renames. Live descriptions follow below.
details={
 1499451668:('FogWatch Replay','Compare foggy road footage with an enhanced replay and inspect vehicle tracks frame by frame.'),
 1381086075:('IntelliTraffic','Forecast hourly traffic at California sensors with LightGBM, weather data and PeMS history.'),
 1345952084:('Financial chatbot','Ask a question about a CSV. Groq interprets it, pandas computes the answer and Plotly charts the result.'),
 1269946337:('Financial report analyzer','Extract metrics from SEC filings, compare companies and export the analysis to Excel.'),
 1451528274:('Cluster Matrix','Group e-commerce customers by purchasing behaviour with K-means clustering.')
}

def card(label,r):
    title,copy=details.get(r['id'],(r['name'],''))
    description=' '.join((r['description'] or '').split())
    summary=copy or description or 'Explore the repository on GitHub.'
    meta=f"{r['language'] or 'Language unreported'}    ·    {r['stargazers_count']} stars    ·    {r['forks_count']} forks    ·    Updated {r['updated_at'][:10]}"
    body=txt(32,38,label,17,green,700,'letter-spacing="3"')
    body+=txt(158,39,textwrap.shorten(title,50,placeholder='…') if len(title)<51 else title[:48]+'…',28,'#f4f7f5',700)
    body+='<path stroke="#68ecaa" stroke-width="2.5" fill="none" d="M943 44l21-21m-18 0h18v18"/>'
    lines=textwrap.wrap(summary,76,max_lines=2,placeholder='…')
    for i,line in enumerate(lines):
        body+=txt(32,79+28*i,line,22,'#d5dfd9')
    height=112+28*len(lines)
    body+=txt(32,height-20,meta,18,grey,400,'xml:space="preserve"')
    alt=f"{title} — {summary} {meta}"
    return panel(height,alt,body),alt,description

def dashboard(repos,days,followers,counts):
    current,best=streaks(days)
    series=sorted(days.items())
    labels=['Public repos','Stars earned','Followers','Contributions','Commits','Pull requests','PR reviews','Current streak','Best streak','Last 30 days']
    numbers=[len(repos),sum(r['stargazers_count'] for r in repos),followers,sum(days.values()),*counts,
             f'{current}d',f'{best}d',sum(n for _,n in series[-30:])]
    desc=' · '.join(f'{k} {v}' for k,v in zip(labels,numbers))
    body=txt(32,42,'GITHUB   /   '+series[0][0]+'   —   '+series[-1][0],19,green,700)
    for i,(k,v) in enumerate(zip(labels,numbers)):
        x=32+193*(i%5)
        y=100+90*(i//5)
        body+=txt(x,y,v,40,'#f4faf6',700)+txt(x,y+27,k,20)
    langs=Counter(r['language'] for r in repos if r['language'] and r['name']!=USER).most_common(4)
    body+=txt(32,274,'Primary language by repository',21,'#eef5f0',700)
    for i,(lang,n) in enumerate(langs):
        y=316+i*34
        body+=txt(32,y,lang[:18],18)+txt(433,y,n,18,green)
        body+=f'<rect x="214" y="{y-12}" width="{190*n/langs[0][1]:.2f}" height="9" fill="#39ce87" rx="4"/>'
    body+=txt(510,274,'Daily contributions',21,'#eef5f0',700)
    recent=series[-30:]
    peak=max(1,max(n for _,n in recent))
    for i,(d,n) in enumerate(recent):
        h=round(n/peak*100)+2
        body+=f'<rect x="{510+15*i}" y="{403-h}" width="10" height="{h}" rx="2" fill="{green if n else grey}"><title>{d} · {n}</title><animate attributeName="opacity" values=".45;1" begin="{i*.04:.2f}s" dur=".7s"/></rect>'
    body+=txt(510,430,recent[0][0],17)+txt(865,430,recent[-1][0],17)
    body+=txt(32,490,'CONTRIBUTION LANDSCAPE',18,green,700,'letter-spacing="2"')
    body+=txt(654,490,'Height follows daily activity',18)
    # Isometric lattice. Each week advances along the long axis, Sunday at the back.
    offset=(date.fromisoformat(series[0][0]).weekday()+1)%7
    peak=max(days.values())
    for i,(day,n) in enumerate(series):
        w,d=divmod(i+offset,7)
        x=148+15*w-15*d
        y=round(610+8.66*(w+d))
        h=round(91*math.sqrt(n/max(1,peak)))
        body+=f'<g transform="translate({x} {y})"><title>{day} · {n}</title>'
        if n:
            body+=f'<path d="M-14 0v-{h}l14 8v{h}z" fill="#11915c"/><path d="M14 0v-{h}l-14 8v{h}z" fill="#075335"/>'
        body+=f'<path d="M-14 -{h}l14 -8 14 8-14 8z" fill="{green if n else "#20342a"}">'
        if n:
            body+=f'<animate attributeName="fill" values="#60eda4;#e7fff2;#60eda4;#60eda4" keyTimes="0;.06;.14;1" dur="8s" begin="-{8-w*.12:.2f}s" repeatCount="indefinite"/>'
        body+='</path></g>'
    body+=txt(46,804,series[0][0],19)+txt(826,919,series[-1][0],19)
    body+=txt(46,1054,'Peak day',19,grey)+txt(46,1090,f'{peak} contributions',29,green,700)
    return panel(1148,desc,body),desc,langs

def render(repos,pins,days,followers,counts,initial=False):
    path=ROOT/'README.md'
    old=path.read_text(encoding='utf8')
    if old.count(START)!=1 or old.count(END)!=1 or old.index(END)<old.index(START):
        raise ValueError('Missing or ambiguous profile markers')
    files={}
    lines=[]
    for i,(label,r) in enumerate(select(repos,pins)):
        name=f'assets/project-{i}.svg'
        files[name],alt,description=card(label,r)
        url='https://github.com/'+r['full_name']
        lines.append(f'<a href="{url}"><img width="100%" src="{name}" alt="{escape(alt)}"></a>')
        if description and r['id'] in details:
            lines.append(f'<details><summary>{escape(r["name"])} · Repository description</summary><p>{escape(description)}</p></details>')
    files['assets/activity.svg'],alt,langs=dashboard(repos,days,followers,counts)
    files['assets/activity-still.svg']=re.sub(r'<animate[^>]*/>', '', files['assets/activity.svg'])
    lines+=['## GitHub activity',f'<picture>\n  <source media="(prefers-reduced-motion: reduce)" srcset="assets/activity-still.svg">\n  <img width="100%" src="assets/activity.svg" alt="{escape(alt)}">\n</picture>',
            '<details><summary>Activity in text</summary><p>'+escape(alt)+'</p><p>Primary languages outside this profile · '+escape(' · '.join(f'{k} ({v})' for k,v in langs))+'</p></details>',
            'Public repositories, stars and followers are account totals. Streaks cover the displayed calendar. '+(
            'Commits and pull requests come from public search. Reviews count submitted reviews on those public results.' if initial else
            'Commit, pull request and review counts cover the GitHub contribution year.')]
    for svg in files.values():
        ET.fromstring(svg)
    files['README.md']=old.split(START)[0]+START+'\n\n'+'\n\n'.join(lines)+'\n\n'+END+old.split(END)[1]
    for file,data in files.items():
        (ROOT/file).write_text(data,encoding='utf8',newline='\n')
    for file in (ROOT/'assets').glob('project-*.svg'):
        if re.fullmatch(r'project-\d+\.svg',file.name) and 'assets/'+file.name not in files:
            file.unlink()

if __name__=='__main__':
    render(*fetch())

