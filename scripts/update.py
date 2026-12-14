from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from math import sin,cos,pi
from urllib.request import Request,urlopen
from collections import Counter
import json,os

def get(url):
    with urlopen(Request(url,headers={'User-Agent':'imsquner-profile'}),timeout=35) as f:
        return f.read().decode()
class Grid(HTMLParser):
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-date' in a and 'data-level' in a:
            days[a['data-date']]=int(a['data-level'])
days={}
if os.getenv('LOCAL_GRID'):
    grid=Path('../../../work/grid').read_text(encoding='utf8')
    repos=json.loads(Path('../../../work/repos').read_bytes())
else:
    grid=get('https://github.com/users/imsquner/contributions')
    repos=json.loads(get('https://api.github.com/users/imsquner/repos?per_page=100'))
Grid().feed(grid)
assert len(days)>=350 and len(repos)>5
dates=sorted(days)
values=[0]*((date.fromisoformat(dates[0]).weekday()+1)%7)+[days[d] for d in dates]
def svg(file,w,h,s):
    Path('images/'+file+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="monospace" fill="#c9d1d9"><rect width="100%" height="100%" fill="#0d1117" rx="14"/>{s}</svg>',encoding='utf8')
def txt(x,y,t,c='#c9d1d9',size=15):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{t}</text>'
active=[i for i,v in enumerate(values) if v]
n=len(active)
assert n
colors=['#21262d','#0e4429','#006d32','#26a641','#39d353']
def pos(i):return (24+i//7*16,58+i%7*16)
s=txt(18,26,'ROVER / 01   +   nearest active day','#79c0ff')+txt(622,26,dates[0]+' - '+dates[-1],'#8b949e')
city=''
for i,v in enumerate(values):
    x,y=pos(i)
    s+=f'<rect x="{x-6}" y="{y-6}" width="13" height="13" rx="3" fill="{colors[v]}"/>'
    x=18+i//7*15+i%7*8
    y=114+i//7*1.4+i%7*10
    h=2+22*v
    city+=f'<g transform="translate({x},{y})"><path fill="{colors[v]}" d="M0 0l7 4 7 -4v-{h}l-7 -4 -7 4Z"/><path fill="#000" opacity=".35" d="M7 4l7 -4v-{h}l-7 4Z"/><path fill="#fff" opacity=".24" d="M0 -{h}l7 -4 7 4 -7 4Z"/></g>'
svg('city',880,264,city)
a=active.pop(0)
path='M%d %d'%pos(a)
while active:
    x,y=pos(a)
    b=min(active,key=lambda j:abs(pos(j)[0]-x)+abs(pos(j)[1]-y))
    active.remove(b)
    path+='H%dV%d'%pos(b)
    a=b
s+=f'<path d="{path}" stroke="#79c0ff" stroke-opacity=".45" fill="none" stroke-width="2" pathLength="1" stroke-dasharray="1"><animate attributeName="stroke-dashoffset" values="1;0" dur="42s" repeatCount="indefinite"/></path><g><animateMotion path="{path}" dur="42s" repeatCount="indefinite"/><rect x="-11" y="-9" width="22" height="18" rx="6" fill="white"/><rect x="-8" y="-5" width="16" height="10" rx="3" fill="#161b22"/><path d="M-4 -2v4M4 -2v4" stroke="#39d353" stroke-width="3"/></g>'
svg('rover',max(880,pos(len(values)-1)[0]+24),184,s)
nums=[sum(v>0 for v in values[i::7]) for i in range(7)]
s=''
for scale in [1,.75,.5,.25,0]:
    points=''
    for i,num in enumerate(nums):
        ang=2*pi*i/7
        r=86*(scale or num/max(nums))
        points+=f'{167+r*sin(ang):.1f},{138-r*cos(ang):.1f} '
        if scale==1:s+=txt(145+121*sin(ang),143-111*cos(ang),'SMTWTFS'[i]+' '+str(num),'#c9d1d9',13)
    s+=f'<polygon points="{points}" fill="{"none" if scale else "#238636"}" fill-opacity=".52" stroke="{"#30363d" if scale else "#56d364"}"/>'
s+=txt(350,52,'ACTIVE DAYS  /  WEEKDAY','#79c0ff')+txt(350,119,str(n),'#7ee787',56)+txt(350,156,dates[0]+' - '+dates[-1])+txt(350,201,'Peak weekday: '+['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][nums.index(max(nums))],'#d2a8ff')
for i,(key,num) in enumerate(zip(['MON','TUE','WED','THU','FRI','SAT','SUN'],nums[1:]+nums[:1])):
    h=num*120/max(nums)
    s+=f'<rect x="{610+i*35}" y="{178-h}" width="21" height="{h}" rx="4" fill="#58a6ff"/>'+txt(610+i*35,202,key,'#8b949e',12)
svg('radar',880,270,s)
repos=[r for r in repos if r['name']!='imsquner' and not r['private']]
langs=Counter(r['language'] or 'Other' for r in repos)
s=txt(25,32,'PUBLIC PROJECT REPOS   /   PRIMARY LANGUAGE','#79c0ff')+txt(25,94,str(len(repos)),'#f0f6fc',46)+txt(150,90,'repos')+txt(270,95,str(sum(r['stargazers_count'] for r in repos))+' stars','#d29922',24)+txt(535,95,str(sum(r['forks_count'] for r in repos))+' forks','#7ee787',24)
for i,(lang,num) in enumerate(langs.most_common(5)):s+=txt(25+i*171,145,lang+' '+str(num),'#d2a8ff')
svg('stats',880,174,s)
p=Path('README.md')
t=p.read_text(encoding='utf8').split('<!-- recent -->')[0]
p.write_text(t+'<!-- recent -->\n\n'+''.join('- '+r['pushed_at'][:10]+' · ['+r['name']+']('+r['html_url']+')\n' for r in sorted(repos,key=lambda r:r['pushed_at'],reverse=True)[:4]),encoding='utf8')
