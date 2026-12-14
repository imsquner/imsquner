from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from math import sin,cos,pi
from collections import Counter
import json

import subprocess
def get(url):
    return subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','35',url]).decode()
class Grid(HTMLParser):
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-date' in a and 'data-level' in a:
            days[a['data-date']]=int(a['data-level'])
days={}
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
for i,v in enumerate(values):
    x,y=pos(i)
    s+=f'<rect x="{x-6}" y="{y-6}" width="13" height="13" rx="3" fill="{colors[v]}"/>'
a=active.pop(0)
path='M%d %d'%pos(a)
while active:
    x,y=pos(a)
    b=min(active,key=lambda j:abs(pos(j)[0]-x)+abs(pos(j)[1]-y))
    active.remove(b)
    path+='H%dV%d'%pos(b)
    a=b
s+=f'<path d="{path}" stroke="#79c0ff" stroke-opacity=".72" fill="none" stroke-width="2" pathLength="1" stroke-dasharray="1"><animate attributeName="stroke-dashoffset" values="1;0" dur="42s" repeatCount="indefinite"/></path><g><circle r="15" fill="none" stroke="#56d364"><animate attributeName="r" values="12;24" dur="1.5s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.5s" repeatCount="indefinite"/></circle><path d="M0 -9V-14" stroke="white" stroke-width="2"/><circle cy="-15" r="3" fill="#56d364"/><animateMotion path="{path}" dur="42s" repeatCount="indefinite"/><rect x="-11" y="-9" width="22" height="18" rx="6" fill="white"/><rect x="-8" y="-5" width="16" height="10" rx="3" fill="#161b22"/><path d="M-4 -2v4M4 -2v4" stroke="#39d353" stroke-width="3"/></g>'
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
s=txt(25,32,'PUBLIC PROJECT REPOSITORIES','#79c0ff')+txt(25,94,str(len(repos)),'#f0f6fc',46)+txt(150,90,'repos')+txt(270,95,str(sum(r['stargazers_count'] for r in repos))+' stars','#d29922',24)+txt(535,95,str(sum(r['forks_count'] for r in repos))+' forks','#7ee787',24)
svg('stats',880,132,s)
p=Path('README.md')
t=p.read_text(encoding='utf8').split('<!-- recent -->')[0]
p.write_text(t+'<!-- recent -->\n\n'+''.join('- '+r['pushed_at'][:10]+' · ['+r['name']+']('+r['html_url']+')\n' for r in sorted(repos,key=lambda r:r['pushed_at'],reverse=True)[:4]),encoding='utf8')
# Use the same public calendar for the two animated views.
import re
from itertools import groupby

def badge(label,value,color):
    left=len(label)*7+14
    w=left+len(str(value))*7+14
    body=f'<rect width="{w}" height="20" fill="#484f58"/><rect x="{left}" width="{w-left}" height="20" fill="{color}"/>'
    return w,body+txt(7,14,label,'white',11)+txt(left+7,14,value,'white',11)

followers=json.loads(get('https://api.github.com/users/imsquner'))['followers']
x=0
body=''
for key,val,color in [('Author','imsquner','#cf4335'),('Repos',len(repos)+1,'#1966ce'),('Followers',followers,'#238636'),('Stars',sum(r['stargazers_count'] for r in repos),'#946200'),('School','WHUT','#4657ae')]:
    width,item=badge(key,val,color)
    body+=f'<g transform="translate({x} 0)">{item}</g>'
    x+=width+5
svg('welcome',x-5,20,body)
featured=re.findall(r'images/star-([\w.-]+)\.svg',t)
assert len(featured)==6
for repo in featured:
    stars=next(r['stargazers_count'] for r in repos if r['name']==repo)
    width,item=badge('★',stars,'#946200')
    svg('star-'+repo,width,20,item)

# An original automatic paddle animation, from the lowest row upward.
targets=[i for i,v in enumerate(values) if v]
targets.sort(key=lambda i:(-(i%7),i if (i%7)%2==0 else -i))
frames=[]
paddle=[]
bricks=txt(20,28,'02  /  BREAKOUT','#79c0ff')+txt(686,28,f'{n} active days','#56d364')
dur=max(48,round(.67*n))
for k,i in enumerate(targets):
    x,y=pos(i)
    prev=pos(targets[k-1])[0] if k else x
    mid=(prev+x)//2
    frames.extend([(mid,233),(x,y+10)])
    paddle.extend([mid,x])
    hit=(2*k+1)/(2*n)
    bricks+=f'<rect x="{x-6}" y="{y-6}" width="13" height="13" rx="2" fill="{colors[max(values[i],2)]}"><animate attributeName="opacity" calcMode="discrete" values="1;0;0" keyTimes="0;{hit:.6f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
frames.append((frames[-1][0],233))
paddle.append(frames[-1][0])
def motion(key,points):
    return f'<animate attributeName="{key}" values="{";".join(map(str,points))}" dur="{dur}s" repeatCount="indefinite"/>'
bricks+='<rect x="10" y="239" width="70" height="7" rx="3" fill="#a5cfff">'+motion('x',[max(4,min(806,x-35)) for x in paddle])+'</rect>'
bricks+='<circle cx="44" cy="223" r="6" fill="#ffca70">'+motion('cx',[a for a,b in frames])+motion('cy',[b for a,b in frames])+'</circle>'
svg('breakout',880,265,bricks)

# Oblique projection. Paint from back to front.
body=txt(24,32,'CONTRIBUTION CITY','#79c0ff',17)+txt(625,32,dates[0]+' - '+dates[-1],'#8b949e')
body+='<path d="M95 170L856 285L780 365L20 250Z" fill="#101e32" stroke="#234267"/>'
for j in range(8):
    body+=f'<path d="M{95-10*j} {170+11*j}l760 114" stroke="#27405d"/>'
for week in range(54):
    body+=f'<path d="M{95+14*week} {170+2.1*week:.1f}l-70 77" stroke="#27405d"/>'
pad=len(values)-len(dates)
for i,v in sorted(enumerate(values),key=lambda p:2.1*(p[0]//7)+11*(p[0]%7)):
    a,b=divmod(i,7)
    x,y=95+14*a-10*b,170+2.1*a+11*b
    h=[2,26,55,89,126][v]
    col=['#263c54','#0b785a','#11aa6a','#2ad47a','#76f78c'][v]
    body+=f'<g transform="translate({x} {y:.1f})"><path d="M-9 10l-7 5 14 2 7 -5Z" opacity=".28" fill="#030810"/><path fill="{col}" d="M-9 10l13 2 9 -10v-{h}l-13 -2 -9 10Z"/><path fill="#010810" opacity=".4" d="M4 12l9 -10v-{h}l-9 10Z"/><path fill="#fff" opacity="{.22 if v else .08}" d="M0 -{h}l13 2 -9 10 -13 -2Z"/></g>'
for i,d in enumerate(dates):
    if d.endswith('-01'):
        a=(i+pad)//7
        body+=txt(15+14*a,276+int(a*2.1),date.fromisoformat(d).strftime('%b'),'#9db6cf',13)
svg('city',880,408,body)

weeks=[sum(v>0 for v in values[i:i+7]) for i in range(0,len(values),7)]
body=txt(25,30,'ACTIVE DAYS PER WEEK','#79c0ff')+txt(618,30,dates[0]+' - '+dates[-1],'#8b949e')
for num in (0,3,7):
    y=168-num*16
    body+=txt(18,y+4,num,'#8b949e',12)+f'<path d="M38 {y}H854" stroke="#253451"/>'
points=' '.join(f'{40+int(i*810/(len(weeks)-1))},{168-16*v}' for i,v in enumerate(weeks))
body+=f'<polygon points="40,168 {points} 850,168" fill="#238636" opacity=".28"/><polyline points="{points}" fill="none" stroke="#56d364" stroke-width="3"/>'
svg('trend',880,190,body)
runs=[len(list(g)) for k,g in groupby(values,bool) if k]
current=runs[-1] if values[-1] else 0
body=txt(26,34,'STREAK  /  DAYS IN WINDOW','#79c0ff')+txt(465,34,'LANGUAGES  /  REPOSITORIES','#79c0ff')
body+=txt(28,99,current,'#56d364',42)+txt(190,99,max(runs),'#ffbd5c',42)+txt(28,130,'Current')+txt(190,130,'Longest')
for i,(l,num) in enumerate(langs.most_common(5)):
    y=65+26*i
    body+=txt(465,y,l[:15])+f'<rect x="623" y="{y-10}" width="{170*num/max(langs.values()):.1f}" height="10" rx="4" fill="#58a6ff"/>'+txt(820,y,num)
body+='<path d="M438 20V190M20 212H860" stroke="#30363d"/>'+txt(26,248,'SELECTED PROJECTS','#79c0ff')
for i,label in enumerate(['Hardware  2','Robotics  1','3D Vision  1','ML  1','Tools  1']):
    body+=txt(26+i*166,285,label,['#56d364','#58a6ff','#d2a8ff','#ffbd5c','#ff7b72'][i])
svg('details',880,310,body)
with p.open('a',encoding='utf8') as f:
    f.write('\n<img src="./assets/divider.svg" width="100%" alt="" />\n\n<p align="center"><i>Build the circuit. Run the robot. Check the result.</i></p>\n')
