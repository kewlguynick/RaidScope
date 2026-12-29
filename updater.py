import json, urllib.request, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'RaidScope/1.1','Cache-Control':'no-cache'})
    with urllib.request.urlopen(req,timeout=22) as r:
        return r.read(50000000)

def update(current,out,notify):
    def read(key):return json.loads((current/(key+'.json')).read_bytes())
    maps=read('maps')
    prior=read('quests')
    notify('Downloading PvE data')
    names=['maps','maps_en','items','items_en','tasks','tasks_en','traders','traders_en','prices','meta']
    def download(key):
        url='https://raw.githubusercontent.com/the-hideout/tarkov-dev/main/src/data/maps.json' if key=='meta' else 'https://json.tarkov.dev/pve/'+key
        return json.loads(fetch(url))
    with ThreadPoolExecutor(4) as pool:
        data=dict(zip(names,pool.map(download,names)))
        meta={v['key']:v for entry in data.pop('meta') for v in entry['maps'] if v.get('svgPath')}
        notify('Checking floor plans')
        def get_svg(key):
            info=meta[key]
            url=info['svgPath']
            if not url.startswith('https://assets.tarkov.dev/maps/svg/'):raise ValueError('Unknown map provider')
            content=fetch(url)
            svg=ET.fromstring(content)
            if not svg.tag.endswith('}svg') or info['svgLayer'] not in [g.get('id') for g in svg]:raise ValueError('Unexpected SVG')
            (out/(key+'.svg')).write_bytes(content)
        list(pool.map(get_svg,{m['art'] for m in maps.values()}-{'end-of-the-line'}))
    for m in maps.values():
        if m['art']=='end-of-the-line':continue
        info=meta[m['art']]
        m.update(bounds=info.get('svgBounds',info['bounds']),rot=info['coordinateRotation'])
        if m.get('plans'):continue
        for lev in m['levels']:
            source=next((v for v in info.get('layers',[]) if v.get('svgLayer')==lev['layer'] and lev['layer']),None)
            if source:lev['zones']=source['extents']
    notify('Building map markers')
    build(maps,prior,data,out)
    notify('Validating data')
    for key,minimum in [('catalog',4000),('quests',350),('prices',1000),('maps',len(maps))]:
        if len(json.loads((out/(key+'.json')).read_bytes()))<minimum:raise ValueError('Incomplete '+key)
    if any(not m['points'] for m in maps.values()):raise ValueError('Missing markers')

def build(maps,prior,data,out):
    def load(k):return data[k]
    def dump(k,d): (out/(k+'.json')).write_text(json.dumps(d,separators=(',',':')),encoding='utf8')
    d=load('maps')['data']
    t=load('tasks')['data']
    items=load('items')['data']['items']
    lang={**load('items_en')['data'],**load('maps_en')['data'],**load('tasks_en')['data']}
    def name(a): return lang.get(a['name'],a['name'])
    catalog={}
    for id,i in items.items():
     p=i.get('properties') or {}
     catalog[id]=[name(i),lang.get(i['shortName'],''),i['width']*i['height'],p.get('damage'),p.get('penetrationPower'),p.get('armorDamage'),i['normalizedName'],'noFlea' in i['types']]
    dump('catalog',catalog)
    dump('prices', {i:p['RUB'] for i,p in load('prices')['data']['prices'].items() if 'RUB' in p})
    traders=load('traders')['data'];lang.update(load('traders_en')['data'])
    def item(i):return name(items[i]) if i in items else 'Unknown item'
    journal={}
    for qid,q in t['tasks'].items():
     steps=[]
     for o in q['objectives']:
      desc=lang.get(o['description'],o['type'])
      if o.get('optional'):desc+=' (optional)'
      if (o.get('count') or 1)>1:desc+=' × '+str(o['count'])
      steps.append(desc)
     keys=list(dict.fromkeys(name(items[i]) for group in q.get('neededKeys',[]) for i in group['keys'] if i in items))
     pre=[name(t['tasks'][r['task']]) for r in q['taskRequirements'] if r['task'] in t['tasks']]
     rewards=[str(a['count'])+' × '+item(a['item']) for a in q['finishRewards']['items']]
     journal[qid]=dict(maps=[],stepIds=[o['id'] for o in q['objectives']],title=name(q),steps=steps,keys=keys,requires=pre,rewards=rewards,trader=name(traders[q['trader']]) if q['trader'] in traders else 'Quest',level=q.get('minPlayerLevel'),xp=q['experience'],link=q.get('wikiLink'),kappa=q.get('kappaRequired'))
     if prior.get(qid,{}).get('gallery'):journal[qid]['gallery']=prior[qid]['gallery']

    for k,m in maps.items():
     b=next(v for v in d['maps'].values() if v['normalizedName']==k)
     m.update(players=b['players'],minutes=b['raidDuration'])
     pts=m['points']=[]
     def add(group,label,o,outline=False):
      p=o.get('position')
      if p:pts.append([group,label,round(p['x'],2),round(p['z'],2),round(p['y'],1),[[round(q['x'],2),round(q['z'],2)] for q in o.get('outline',[])] if outline else []])
     for e in b['transits']:add('Transit','To '+name(d['maps'][e['map']]),e)
     for e in b['hazards']:add('Danger',e['hazardType'],e,True)
     for e in b['spawns']:
      if 'player' in e['categories']:add('Spawn',' / '.join(e['sides'])+' spawn',e)
     for e in b['lootContainers']:add('Loot',d['lootContainers'][e['lootContainer']]['normalizedName'].replace('-',' ').title(),e)
     def add(group,label,p,info):
      if p:pts.append([group,label,round(p['x'],2),round(p['z'],2),round(p['y'],1),[],info])
     for e in b['extracts']:
      desc=['Check your in-raid extraction list for availability.']
      if e['switches']:desc.insert(0,'Requires switch activation.')
      if e.get('transferItem'):desc.insert(0,'Transfer item: '+item(e['transferItem']['item']))
      if 'co-op' in name(e).lower():desc.insert(0,'Requires a PMC and a Scav together.')
      add((e.get('faction') or 'shared').upper(),name(e),e['position'],dict(notes=desc))
     for e in b['locks']:
      i=e.get('key');notes=['Lock type: '+e['lockType']]
      if e.get('needsPower'):notes.append('Power required')
      if i in items:
       key=items[i];notes.append(lang.get(key['description'],''))
       uses=(key.get('properties') or {}).get('uses')
       if uses:notes.append(str(uses)+' uses')
      add('Keys',item(i) if i else 'Locked room',e['position'],dict(notes=notes,link=items.get(i,{}).get('link')))
     m['roster']=[]
     for a in b['bosses']:
      boss=name(d['mobs'][a['mob']])
      if boss in ['BEAR','USEC','Rogue','Raider','AF','Santa Claus','Black Div.','Black\nDivision','Povodyr Follower']:continue
      escorts=list(dict.fromkeys(name(d['mobs'][e['mob']]) for e in a['escorts'] if e['mob'] in d['mobs']))
      m['roster'].append(boss)
      if k=='end-of-the-line':
       for zone in a['spawnLocations']:
        for pos in zone['positions']:add('Boss',boss,pos,dict(notes=['Possible spawn area']))
       continue
      for z in a['spawnLocations']:
       ps=z['positions']
       if not ps:continue
       mid={ax:sum(p[ax] for p in ps)/len(ps) for ax in 'xz'}
       pos=min(ps,key=lambda p:sum((p[ax]-mid[ax])**2 for ax in 'xz'))
       notes=['PvE map spawn chance · '+format(a['spawnChance'],'.0%'),'Possible spawn area · '+z['name'].replace('_',' '),'Representative location only. Boss presence is not tracked.']
       if escorts:notes.append('Escorts: '+', '.join(escorts))
       add('Boss',boss,pos,dict(notes=notes))
     m['quests']={}
     if k=='end-of-the-line':
      for lock in b['padlocks']:add('Locks','Padlock',lock['position'],{})
     for qid,q in t['tasks'].items():
      spots=[]
      for j,o in enumerate(q['objectives']):
       for z in o.get('zones',[]):
        if z['map']==b['id']:spots.append((j,z['position']))
       for z in o.get('possibleLocations',[]):
        if z['map']==b['id']:spots.extend((j,p) for p in z['positions'])
      if not spots:continue
      keys=[item(i) for group in q.get('neededKeys',[]) if group['map']==b['id'] for i in group['keys']]
      task=journal[qid]
      task['maps'].append(k)
      m['quests'][qid]=dict(task,keys=keys)
      for j,p in spots:add('Tasks',task['title']+' · '+task['steps'][j],p,dict(id=qid,step=j))
    dump('maps',maps)
    links={p[6].get('link') for m in maps.values() for p in m['points'] if p[0]=='Keys'}
    dump('keyinfo',{i:[o.get('wikiLink'),o.get('image512pxLink'),o.get('iconLink')] for i,o in items.items() if o.get('link') and o['link'] in links})
    dump('quests',journal)

