import re
# Theme codebook: (key, label, group, description, regex)
THEMES = [
 ('proximity','Proximity / nearby destinations','Where you can go','Things are close, within walking distance, reachable on foot',
  r"\b(close|closeness|nearby|near\b|proximity|proximate|within\b|walking distance|walk(ing)? radius|reach|reachable|accessible on foot|on foot|get to|access\b|short walk|short distance|reasonable (walk|distance|time)|places (to|worth)|things (to walk|worth)|something (close|to walk)|destinations?)"),
 ('carfree','Not needing a car','Where you can go','Can live / do errands without driving or owning a car',
  r"(without (a |the |using a |needing a |owning a |having to (drive|get into|use|rely)|driving|relying|requiring|the need)|without (getting|having) (in|into) (a|my|the) car|(don'?t|do not|no|not) (need|needing|have to|require|rely|depend)\w* (a |to |on |the |my )?(car|drive|driving|vehicle|automobile|motor)|car[- ]free|car is optional|car optional|optional.{0,20}car|no need for (a )?car|need (for )?(a|your|my) car|not car[- ](dependent|cent|centric)|non[- ]car|car[- ]centric|car dependent|owning a car|own a car|easier (to walk )?than (to )?driv|instead of (driving|relying)|rather than (a )?car|rather than driv|not (having|needing) to (drive|get)|less effort than loading|once or twice a week|car trips|automobile is unnecessary|choose not to|choosing to use a car|never.{0,10}drive|get (in|into) (a|my|the) car|put the kids in my car|rely(ing)? (as much )?on (a |private |motorized |the )?(car|vehicle|automobile)|without (the use of a|a private)|personal automobile|mode of transportation other)"),
 ('daily','Daily needs & errands','Where you can go','Everyday errands, necessities, essentials, weekly needs',
  r"\b(daily|everyday|every day|day[- ]to[- ]day|errands?|necessit|essential|basic needs|weekly|routine|chores|regular(ly)? (basis|visit|errand|need|use)|needs\b|life'?s errands|common activities|incidentals|frequent)"),
 ('infra','Sidewalks & pedestrian infrastructure','How it feels to walk','Sidewalks, crosswalks, paths, signals, ramps, curb cuts',
  r"(side ?walk|cross ?walk|walkway|footpath|pedestrian (infra|path|way|walkway|only|friendly|focused|crossing)|ped infra|paths?\b|trails?\b|curb|ramps?\b|crossing signal|pedestrian signal|street ?light|lighting|well lit|bollard|infrastructure|crossings?\b|shoulder|lit\b)"),
 ('traffic','Traffic safety & road design','How it feels to walk','Speeds, lane widths, stroads, highways, being protected from cars',
  r"(traffic|\bmph\b|speed|hit by|highway|freeway|stroad|\blanes?\b|wide roads?|roads aren|narrow(er)? (streets?|roads?)|small streets|cars? (don'?t|do not|are not|aren'?t|going|driving|whizz|move|travel)|vehicles? move|protect(ed|ion)? from (cars|auto|vehicle)|\bfast\b|intersection|thoroughfare|arterial|barrier roads|parking lots?|dangerous (roads|intersections|crossing)|cross(ing)? (a |any |the )?(major|busy|street|road|highway|stroad)|conflict between walkers|separated from cars|buffer between|turn on red|daylighting|drivable|yielding to pedestrians|stop for pedestrians|interference for cars|absence of or protection)"),
 ('crime','Crime, disorder & public order','How it feels to walk','Crime, homelessness, drugs, beggars, graffiti, cleanliness, public order',
  r"(crime|criminal|mugg|homeless|beggar|drug|addict|disorder|graffiti|vandal|public order|public safety|violence|threatening|garbage|trash|sanitary|clean\b|cleanliness|safe at night|at night|feel(s)? safe to be outdoors|without fear|social functioning)"),
 ('safety','Safety (general mention)','How it feels to walk','Any mention of safe / safety / danger',
  r"\b(safe|safely|safety|safer|unsafe|danger|dangerous|threat|risk|fear)\w*"),
 ('pleasant','Pleasant, comfortable & beautiful','How it feels to walk','Pleasant, enjoyable, comfortable, scenic, interesting, trees, shade',
  r"(pleasant|pleasur|enjoy|comfortabl|comfort\b|comforts|nice\b|beautiful|scenic|scenery|aesthetic|attractive|inviting|interesting|cute|charm|trees?\b|shade|green space|human[- ]scale|humanized|landscaping|porches|front yards|street wall|architecture|quiet|noise|loud|clean air|look at)"),
 ('weather','Weather, climate & terrain','How it feels to walk','Weather, heat, cold, hills, flatness, sweat',
  r"\b(weather|climate|humid|hot|cold|snow|ice|rainy?|sweat\w*|sweaty|hilly|hills?|flat|terrain|elevation|seasonable|degrees|sun)\b"),
 ('kids','Children & family','Who it is for','Kids, children, toddlers, strollers, families, school runs',
  r"\b(kids?|kid'?s|children|child'?s?|toddlers?|baby|strollers?|famil(y|ies)|mom\b|pregnant|tweens?|teens?|\d+ ?year old|preschool|nursery)"),
 ('kidindep','Children walking independently','Who it is for','Kids can go places on their own, without adult supervision',
  r"(without (adult|needing an adult)|independently|on their own|by themselves|walk ahead|let (my|your) (child|kid|\d+)|my child run|tween can|year old (child )?(to|can|walk)|kids? (are able|can|could) (to )?(walk|safely|play|ride)|children (are able|can) (to )?(play|walk|roam)|four feet tall child|small child'?s ability|roam)"),
 ('access','Accessibility, elderly & mobility','Who it is for','Wheelchairs, strollers, seniors, disability, mobility',
  r"(wheelchair|disabilit|mobility|senior|elderly|bad knees|able[- ]bodied|stroller|curb cut|ramps|accessib)"),
 ('transit','Public transit','How you get there','Buses, metro, subway, train, light rail, public transportation',
  r"(transit|\bbus\b|buses|bus (line|stop|ride)|metro\b|subway|light rail|train|street ?car|public transport|mass transport|tram)"),
 ('bike','Biking & micromobility','How you get there','Bike lanes, bikes, scooters',
  r"(\bbik(e|es|ing)\b|bicycl|bikelane|e-?bike|scooter)"),
 ('density','Density, mixed use & urban form','Urban form','Density, mixed use, zoning, compact blocks, parking lots, strip malls',
  r"(dens(e|ity)|mixed[- ]use|mixed use|mix of (uses|shops)|mixed zoning|zoning|compact|lot sizes|parking lot|strip mall|built up|human[- ]scale|setbacks|frontage|apartments?|high rise|street ?car (neighbo|suburb)|downtown|main street|village|neighborhood center|cluster|multi family|retail mixed)"),
 ('social','Community, people & social life','Who it is for','Friends, neighbors, community, other people walking, third places',
  r"(friend|\bneighbo(u)?rs?\b|neighbo(u)?rl|community|social|third (place|space)|people (walking|actually walking|around)|other pedestrian|\balive\b|see .{0,15}walking|steady amount of other people|conversation|gather|meet (with|their)|pedestrian within sight)"),
 ('recreation','Walking for pleasure / recreation','Where you can go','Strolls, walks for fun, trails, exercise, recreation',
  r"(for pleasure|recreation|stroll|go for (long )?walks|evening walk|take (a|short) walks?|exercise|fitness|hik(e|ing)|\btrails?\b|take a walk|walk(ing)? in the woods)"),
 ('church','Church / worship','Destinations','Church, place of worship, mass',
  r"(church|worship|mass\b|synagogue|mosque|parish)"),
]
DEST = [
 ('Grocery / market', r"(grocer|supermarket|market\b|markets\b|bodega|corner store|convenience store|food\b|fresh food)"),
 ('Restaurants / dining', r"(restaurant|dining|dinner|diner|eat(ing)? out|eatery|grab a bite|meal|bagel|ice cream|resteraunt|resturant|food and beverage)"),
 ('Cafés / coffee', r"(caf[eé]|coffee|bakery)"),
 ('Bars / pubs', r"(\bbars?\b|pub\b|pubs|wine bar|drinks)"),
 ('Shops / retail', r"(shop|stores?\b|retail|commerce|commercial|businesses|bookstore|boutique|department store|hardware)"),
 ('Parks / playgrounds', r"(park\b|parks|playground|green ?space|recreation)"),
 ('School', r"(school|preschool|education|nursery)"),
 ('Church / worship', r"(church|worship|mass\b)"),
 ('Library', r"(librar)"),
 ('Work / office', r"(\bwork\b|workplace|office|employment|commut|job)"),
 ('Friends & neighbors', r"(friend|neighbo)"),
 ('Pharmacy / drugstore', r"(pharmac|drug ?store|prescription|cvs|toiletries)"),
 ('Doctor / medical', r"(doctor|medical|dentist|clinic|hospital|healthcare)"),
 ('Post office / civic', r"(post office|\bpost\b|city hall|polling|community center|government)"),
 ('Transit stop', r"(transit|bus stop|metro|subway|train station|light rail|station)"),
 ('Gym / fitness', r"(\bgym|fitness|pool)"),
 ('Entertainment', r"(entertainment|theater|theatre|movie|venue|museum|cultural)"),
 ('Bank / services', r"(bank|atm|dry clean|barber|haircut|salon|laundr)"),
]
def code(text):
    t=text.lower()
    return {k: bool(re.search(rx,t)) for k,_,_,_,rx in THEMES}
def dests(text):
    t=text.lower()
    return [n for n,rx in DEST if re.search(rx,t)]

CARWORD=r"\b(car|cars|drive|driving|vehicle|vehicles|automobile|motorized|motor)\b"
CUE=r"(without|no need|n'?t need|not need|need not|not hav\w* to|n'?t have to|not requir|minimal requirement|requiring|forego|optional|little to no|rely|relying|depend|instead of|rather than|than (to )?(drive|driving|a car|loading)|easier to walk than|unnecessary|once or twice|not car|non[- ]car|car[- ](free|dependent|centric|cent)|choose not|n'?t (always )?need|not (always )?need|not having to|n'?t think twice|need for (a |your |my )?$|considering|never|own(ing)? a|absence of a personal|getting in(to)? (a|my|the)$|get(ting)? in(to)? (a|my|the) ?$|put the kids in my|use (a|my|the)$|vs\.?|versus|not .{0,20}than)"
def carfree(text):
    t=text.lower()
    if re.search(r"(car[- ]free|car[- ]optional|not car[- ]\w+|non[- ]car|car[- ]centric|car[- ]dependent|own(ing)? a car|drive once or twice|have to drive|without (driving|a vehicle|using a car)|minimal requirement of a car|forego a car|rely(ing)? on (a |private |motorized |the )?(car|vehicle|automobile)|deliveries driven|time competitive to walk versus a car|easier to walk than (to )?drive|easier .{0,30}than to drive|rather than (by )?(a )?car|walking .{0,40}than by driving|walk to a place versus drive|private automobile|personal automobile|personal investment in a mode)",t): return True
    for m in re.finditer(CARWORD,t):
        pre=t[max(0,m.start()-45):m.start()]
        post=t[m.end():m.end()+12]
        if re.search(r"(hit by|fear|danger|friction|middle of|being|worried|because)",pre) or re.search(r"^\s*(going|traffic|move|or bike)",post): continue
        if re.search(r"(without|no need|n'?t need|not need|need not|not hav\w* to|n'?t have to|not requir|requiring|optional|little to no|instead of|unnecessary|not having to|n'?t (always )?need|getting in|get in|put the kids in|considering|don'?t depend|loading up)",pre): return True
    return False
DIST_WORDS={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'fifteen':15,'twenty':20,'thirty':30,'forty':40}
def distances(text):
    """Return list of (minutes, snippet) walking-distance thresholds mentioned."""
    t=text.lower().replace('–','-')
    out=[]
    num=r"(\d+(?:\.\d+)?|"+'|'.join(DIST_WORDS)+r")"
    def val(x):
        return float(DIST_WORDS.get(x,x)) if x not in DIST_WORDS else float(DIST_WORDS[x])
    for m in re.finditer(num+r"(?:\s*(?:-|to|or)\s*"+num+r")?\s*(?:-?ish)?\s*-?\s*(?:min\b|mins\b|minutes?\b|m walk|m\)|m\b(?= walk))",t):
        a=val(m.group(1)); b=val(m.group(2)) if m.group(2) else a
        ctx=t[max(0,m.start()-25):m.end()+25]
        if 'bus' in ctx and 'ride' in ctx: continue
        if 'by car' in ctx: continue
        out.append((max(a,b),m.group(0)))
    if re.search(r"half (an )?hour",t): out.append((30,'half hour'))
    if re.search(r"under an hour",t): out.append((60,'under an hour'))
    # miles
    for m in re.finditer(r"(\d+(?:\.\d+)?|\.\d+|\d/\d|a|one|two|half a|half|quarter|a quarter|a third|third of a|couple of|a couple of|1/4-1/2|1-2|1 to 1\.5|2-3)\s*(?:-|\s)?(miles?)\b",t):
        q=m.group(1).strip()
        mp={'a':1,'one':1,'two':2,'half a':.5,'half':.5,'quarter':.25,'a quarter':.25,'a third':1/3,'third of a':1/3,'couple of':2,'a couple of':2,'1/4-1/2':.5,'1-2':2,'1 to 1.5':1.5,'2-3':3}
        if q in mp: mi=mp[q]
        elif '/' in q: a,b=q.split('/'); mi=float(a)/float(b)
        else: mi=float(q)
        ctx=t[max(0,m.start()-30):m.end()+10]
        if mi>5 or 'over' in ctx[-15:]: continue
        out.append((mi*20,m.group(0)))
    for m in re.finditer(r"(\d+)\s*meters",t):
        out.append((float(m.group(1))/1609*20,m.group(0)))
    return out
