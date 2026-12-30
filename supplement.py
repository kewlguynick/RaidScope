"""Community quest supplements. Coordinates are approximate search areas in X,Z,Y order."""
import html,json,re,time,urllib.request,urllib.parse,threading
from pathlib import Path

WIKI='https://escapefromtarkov.fandom.com/wiki/'
DIRECTORY='https://www.eftarkov.com/task/'
def entry(title,trader,steps,maps,link,**fields):
    return dict(title=title,trader=trader,steps=steps,maps=maps,link=link,
                keys=[],requires=[],rewards=[],**fields)

chain={}
def add(code,name,locations,steps,pins=(),xp=None,previous='',note=''):
    qid='6afff81825e7cd0e1237'+code if len(code)==4 else code
    title='The Guiding Hand - '+name
    url=WIKI+urllib.parse.quote(title.replace(' ','_')) if len(chain)<8 else DIRECTORY+qid
    task=entry(title,'Jaeger' if code!='ec23' else 'Trader disputed · check in game',
               steps,locations.split(),url,order=len(chain)+1,pins=pins,xp=xp,note=note)
    if previous:task['requires']=['The Guiding Hand - '+previous]
    chain[qid]=task

E='end-of-the-line'
add('ebb5','Failed Retreat','reserve',[
    'Inspect the Reserve transit to Woods.','Search the first guard barracks.','Search the second guard barracks.'],
    [('reserve',0,210,-207,-6),('reserve',1,192,-208,-6),('reserve',2,160,-227,-6)],28000,note='Requires Jaeger loyalty 2.')
add('ebbb','Trails','lighthouse woods customs',[
    'Lighthouse · Read the note on the body near the Shoreline transit.',
    'Woods · Read the note near the Lighthouse transit.',
    'Customs · Read the note near the Reserve transit.'],
    [('lighthouse',0,-299,-141,17),('woods',1,496,329,-17),('customs',2,657,120,2)],28000,'Failed Retreat')
add('6b15df609298d1d930024d69',"In Beast's Skin",'',[
    'Finish The Mark.','Finish Blind Ones.','Finish Master of The Dark.'],previous='Trails',
    note='Complete the three trials to unlock both Woods transits. See the individual trials for locations.')
add('ebd3','The Mark','lighthouse reserve shoreline',[
    "Lighthouse · Hide a Killer’s knife at the Mountain Pass sandbags.",
    "Reserve · Hide a Killer’s knife by the red sand bin at Cliff Descent.",
    "Shoreline · Hide a Killer’s knife by the spruce across the stream near Climber’s Trail."],
    [('lighthouse',0,-174,-64,41),('reserve',1,6,202,21),('shoreline',2,-194,-377,-1)],28000,'Trails',
    'Bring one knife per stash. Check the matching map photo for the exact spot.')
add('ebe3','Blind Ones','woods lighthouse reserve',['Kill two PMCs without dying on Woods, Lighthouse or Reserve.'],
    xp=28000,previous='Trails',note='Map-wide trial. Any location on the listed maps counts.')
add('ebe4','Master of The Dark','woods interchange lighthouse customs',
    [f'{m} · Kill three targets between 22:00 and 06:00.' for m in ('Woods','Interchange','Lighthouse','Customs')],
    xp=28000,previous='Trails',note='Map-wide trial. Track each map separately.')
add('ec0b','Invitation','woods '+E,[
    'Take either Woods transit to End of the Line.','Follow the signs to Boris at the station.',
    'Collect the recording from the pallet below the control room.',
    'Inspect the prisoner holding area (optional).','Inspect the torture room (optional).',
    'Find the Rostekhnadzor report beneath the overturned control-room table.',
    'Recover the tunnel map (optional).','Deliver the report.',
    'Collect A.P.’s order on the control-room drawers.','Deliver the TerraGroup data.'],
    [('woods',0,-268.23,-411.44,8),('woods',0,-156.91,-271.65,52.8),
     (E,1,86,1,-22),(E,2,87,9,-22),(E,5,60,-2,-17),(E,8,57,-3,-17)],65000,"In Beast's Skin",
    'Woods has a bunker route and a mountain route. The station documents are upstairs from the recording.')
add('ec23','Price of Scientific Discovery',E,[
    'Kill five of Povodyr’s followers.','Search G1 · laboratory lobby.','Search T1 · checkpoint.',
    'Search R8 · operating room.','Take the note from the dead scientist’s hand in R8.','Deliver the note.'],
    [(E,1,10,32,6),(E,2,15,10,6),(E,3,-47,60,6),(E,4,-47,53,6)],65000,'Invitation',
    'Look on the laboratory floor. The wiki lists Prapor and the task directory lists Jaeger.')
add('ec46','Last Trump Card',E,['Locate the hall leading to the reactor.','Search the reactor approach.'],
    [(E,0,13,5,6),(E,1,13,-2,6)],previous='Price of Scientific Discovery',note='Laboratory floor · reactor access hall.')
add('ebb0','Dead Land',E,['Inspect the elevator shaft.','Inspect the ventilation shaft.',
    'Recover the case containing the NODE-3 research report.','Deliver the case.'],
    previous='Last Trump Card',note='No verified shaft or case coordinates yet.')

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'RaidScope/1.2'})
    with urllib.request.urlopen(req,timeout=9) as response:
        return response.read(3000000).decode('utf8')

def plain(text):
    text=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]+)\]\]',r'\1',text)
    return html.unescape(re.sub(r'<[^>]*>|\{\{.*?\}\}|\'{2,}','',text)).strip()

def lookup(qid,title=''):
    if not title:
        page=fetch(DIRECTORY+qid)
        match=re.search(r'class="task-title-en[^"]*">\s*([^<]+)',page)
        if not match:return None
        title=plain(match[1])
    slug=urllib.parse.quote(title.replace(' ','_'),safe='')
    result=entry(title,'Task directory',[],[],DIRECTORY+qid,note='No wiki objectives found yet.')
    data=json.loads(fetch(WIKI.split('/wiki/')[0]+'/api.php?action=parse&redirects=1&prop=wikitext&format=json&page='+slug))
    if 'parse' not in data:return result
    raw=data['parse']['wikitext']['*']
    section=re.search(r'^==\s*Objectives\s*==\s*$(.*?)(?=^==[^=]|\Z)',raw,re.M|re.S|re.I)
    if not section:return result
    steps=[plain(line.lstrip('* ')) for line in section[1].splitlines() if line.startswith('*')]
    trader=re.search(r'(?im)^\|\s*given by\s*=(.*)',raw)
    area=re.search(r'(?im)^\|\s*location\s*=(.*)',raw)
    places=(area[1] if area else '')+' '+section[1]
    maps=[m for m in ('reserve','woods','customs','lighthouse','shoreline','interchange','factory','streets-of-tarkov','ground-zero','terminal',E)
          if re.search(r'\b'+m.replace('-',' ')+r'\b',places,re.I)]
    return entry(data['parse']['title'],plain(trader[1]) if trader else 'Wiki',steps,maps,WIKI+slug,
                 note='Wiki fallback · No verified coordinates. Use the guide for locations.')

class Fallback:
    def __init__(self,root):
        self.file=Path(root)/'wiki-cache.json'
        self.lock=threading.Lock()
        try:self.cache=json.loads(self.file.read_bytes())
        except (OSError,ValueError):self.cache={}
    def tasks(self,events,known):
        result={}
        for q in events.copy().keys()-known-chain.keys():
            record=self.cache.get(q,{})
            result[q]=record.get('task') or entry('Unmatched · '+q,'PvE log',[],[],None,
                note='No match yet. Enter the exact wiki quest title to link this ID locally.')
            result[q]=dict(result[q],fallback=True)
        return result
    def resolve(self,q,title=''):
        try:task=lookup(q,title)
        except Exception:task=None
        if title and (not task or not task['steps']):return False
        with self.lock:
            old=self.cache.get(q,{})
            if old.get('manual') and not title:return False
            self.cache[q]=dict(task=task or old.get('task'),manual=bool(title),
                               expires=time.time()+(86400 if task else 21600))
            try:
                tmp=self.file.with_suffix('.tmp')
                tmp.write_text(json.dumps(self.cache),encoding='utf8')
                tmp.replace(self.file)
            except OSError:pass
        return True
    def worker(self,events,state,known):
        while True:
            snapshot=events.copy()
            pending=[q for q in self.tasks(snapshot,known()) if self.cache.get(q,{}).get('expires',0)<time.time()
                     and not self.cache.get(q,{}).get('manual')]
            if pending:
                q=max(pending,key=lambda i:(snapshot[i][1]=='Active',snapshot[i][0]))
                if self.resolve(q):state['progress']+=1
            time.sleep(2 if pending else 5)
