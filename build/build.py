from load import *; from themes import *
import json, re, collections
df,sp,labels=load()
T=df.columns[19]
sp['rid']=sp.Vrid.astype(int)
# feature list, canonical order
feat_names=[labels[f'var6O{i}'] for i in range(5,39)]
VERS={'A':6,'B':7,'C':8}
shown={}
for v,num in VERS.items():
    cols=[c for c in sp.columns if c.startswith(f'var{num}O')]
    sub=sp[sp[cols[0]]!='']
    shown[v]=[i for i,c in enumerate(cols) if (sub[c]=='1').sum()>0]
spi=sp.set_index('rid')
STOP=set("""a about above after again all also am an and any are aren't as at be because been being below between both but by can can't cannot could couldn't did didn't do does doesn't doing don't down during each few for from further had hasn't have haven't having he her here hers herself him himself his how i i'd i'm i've if in into is isn't it it's its itself just let's me more most my myself no nor not of off on once only or other ought our ours ourselves out over own same she should shouldn't so some such than that that's the their theirs them themselves then there there's these they they're this those through to too under until up very was wasn't we we're were weren't what what's when where which while who whom why will with won't would wouldn't you you're your yours yourself yourselves etc e.g eg i.e ie like one ones get gets getting go going goes able also maybe may might much many lot lots well even still really things thing something someone somewhere place places area areas mean means meaning say says said think describe described someone's person people's way ways within without either example less least use used using via per something's 's has have want wants ideally around enough generally two three must take often include includes including amount along ability whether every any kind sort probably usually typically basically pretty quite certain sure need's isn't i'll you'll it'll they'd 've don did does doesn won wouldn shouldn""".split())
CORE={'walk','walkable','walking','walkability','walks','walked'}
PHRASES=[(r"grocery stores?|groceries|grocery|supermarkets?","grocery"),(r"coffee shops?|cafes?|cafés?","coffee/cafe"),(r"public transit|public transportation|mass transit|public transport","public transit"),
 (r"walking distance","walking distance"),(r"side ?walks?","sidewalk"),(r"cross ?walks?","crosswalk"),(r"speed limits?","speed limit"),(r"third places?|third spaces?","third place"),
 (r"day[- ]to[- ]day|everyday|every day|daily","daily"),(r"restaurants?","restaurant"),(r"playgrounds?","playground"),(r"parks\b","park"),(r"shops\b","shop"),(r"stores\b","store"),
 (r"kids\b|children|child\b|kid's","kids"),(r"cars\b","car"),(r"neighbou?rhoods?","neighborhood"),(r"neighbou?rs\b|neighbou?r\b","neighbors"),(r"friends\b|friend's","friends"),
 (r"minutes?\b|mins?\b","min"),(r"miles\b","mile"),(r"amenities|amenity","amenities"),(r"churches","church"),(r"schools\b","school"),(r"errands?","errands"),(r"bars\b","bar"),
 (r"necessities|necessity","necessities"),(r"essentials","essential"),(r"destinations?","destinations"),(r"businesses","business"),(r"services\b","service"),(r"streets\b","street"),(r"roads\b","road"),
 (r"trees\b","tree"),(r"bikes?|biking|bicycles?","bike"),(r"libraries","library"),(r"pedestrians\b","pedestrian"),(r"crossings\b","crossing"),(r"intersections\b","intersection"),(r"highways\b","highway"),
 (r"strollers\b","stroller"),(r"pharmacies","pharmacy"),(r"homes\b","home"),(r"houses\b","house"),(r"paths\b","path"),(r"trails\b","trail"),(r"lanes\b","lane"),(r"blocks\b","block"),(r"needs\b|needing","need"),(r"locations\b","location"),(r"reasonably","reasonable"),(r"walks\b|walked\b","walk"),(r"safely","safe"),(r"vehicles\b","vehicle"),(r"drives\b|driving","drive"),
 (r"easily","easy"),(r"conveniently|convenience","convenient"),(r"comfortably","comfortable"),(r"pleasantly","pleasant"),(r"accessible|accessibility","access")]
def tokens(s):
    t=s.lower().replace('’',"'").replace('–','-')
    t=re.sub(r"(\d+)\s*(?:-|to)\s*(\d+)\s*(?:-?ish)?\s*(?:minutes?|mins?|m)\b",r" \2-min ",t)
    t=re.sub(r"(\d+)\s*-?\s*(?:ish)?\s*(?:minutes?|mins?|m)\b(?= walk| radius|\)|\.|,| or)?",r" \1-min ",t)
    for rx,rep in PHRASES: t=re.sub(r"\b(?:"+rx+r")",rep.replace(' ','_'),t)
    words=re.findall(r"[a-z0-9_/'+]+(?:-[a-z0-9_]+)*",t)
    out=[]
    for w in words:
        w=w.strip("'").replace("'s","")
        if not w or w in STOP or len(w)<2 and not w.isdigit(): continue
        if w.isdigit(): continue
        out.append(w.replace('_',' '))
    return out
def bucket(v,bins):
    for lab,f in bins:
        if f(v): return lab
    return None
recs=[]
for _,r in df.iterrows():
    rid=int(r['Response ID']); txt=r[T] if isinstance(r[T],str) else ''
    txt=' '.join(txt.split())
    complete=r['Status']=='Complete'
    if not complete and not txt: continue
    rec={'id':rid,'c':1 if complete else 0}
    if txt and len(txt.split())>=2 and not re.match(r'(?i)n/a',txt): rec['ok']=1
    if txt:
        th=code(txt); th['carfree']=carfree(txt)
        rec['th']=[k for k,v in th.items() if v]
        rec['de']=dests(txt)
        ds=distances(txt)
        if ds: rec['dist']=round(max(a for a,_ in ds),1); rec['distTxt']=[b for _,b in ds]
        rec['tok']=tokens(txt)
        rec['wc']=len(txt.split())
    if complete:
        g=lambda q: r[q] if isinstance(r[q],str) else (None if pd.isna(r[q]) else r[q])
        age=r['How old are you?']
        kids=str(g('How many children do you have?')); ideal=str(g('In an ideal world, how many children would you wish to have?'))
        kn=6 if kids=='6+' else int(kids); idn=6 if ideal=='6+' else int(ideal)
        home=g('In your ideal world, how big of a home would you like to live in?')
        beds=g('In your ideal world, how many bedrooms or offices (i.e. regularly-finished rooms that close off for themselves) would you like to have in a home you live in?')
        bn=int(beds[0])
        married=g('Are you married?')
        now=g('Would you say where you currently live is "walkable"?'); grew=g('What about where you grew up, perhaps around age 10-15; was that place "walkable"?')
        rec['d']={
          'loc':g('How would you describe where you live?'),
          'age':bucket(age,[('Under 30',lambda a:a<30),('30–39',lambda a:a<40),('40–49',lambda a:a<50),('50+',lambda a:True)]),
          'ageN':int(age),
          'married':married,
          'kids':'0' if kn==0 else ('1–2' if kn<=2 else '3+'),
          'kidsN':kids,
          'ideal':'0–2' if idn<=2 else ('3' if idn==3 else ('4' if idn==4 else '5+')),
          'idealN':ideal,
          'gap':'Wants more kids than they have' if idn>kn else 'At or above ideal family size',
          'stage':('Parent' if kn>0 else ('Married, no kids' if married=='Yes' else 'Unmarried, no kids')),
          'now':now,'grew':grew,
          'traj':{('Yes','Yes'):'Walkable then & now',('No','Yes'):'Moved into walkability',('Yes','No'):'Moved out of walkability',('No','No'):'Never walkable'}[(grew,now)],
          'home':('Under 1,500 sq ft' if home.startswith(('<','500','1000')) else ('1,500–2,500 sq ft' if home.startswith('1500') else '2,500+ sq ft')),
          'homeRaw':home,
          'beds':'1–3 rooms' if bn<=3 else ('4 rooms' if bn==4 else '5+ rooms'),
        }
        s=spi.loc[rid]
        v=[k for k,num in VERS.items() if s[f'var{num}O{ {6:5,7:39,8:73}[num] }']!=''][0]
        num=VERS[v]; base={6:5,7:39,8:73}[num]
        rec['v']=v
        rec['f']={str(i):int(s[f'var{num}O{base+i}']=='1') for i in shown[v]}
    recs.append(rec)
out={'features':feat_names,'shown':shown,
     'themes':[{'k':k,'label':l,'group':g,'desc':ds} for k,l,g,ds,_ in THEMES]+[],
     'dests':[n for n,_ in DEST],'recs':recs}
# carfree label
for th in out['themes']:
    if th['k']=='carfree': th['desc']='Can live, run errands, or go days without driving or owning a car'
json.dump(out,open(os.path.join(HERE,'..','data.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(recs),'records written')
