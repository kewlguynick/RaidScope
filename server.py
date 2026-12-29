import json,math,re,time,threading,sys,webbrowser,os,urllib.request
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
ROOT=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
PORT=47832 if '--test' in sys.argv else 47831
URL=f'http://127.0.0.1:{PORT}'
folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Documents'/'Escape from Tarkov'/'Screenshots'
def parse(s):
    try:
        _,xyz,quat,_=s.split('_',3)
        x,y,z=map(float,xyz.split(','))
        a,b,c,d=map(float,quat.split(','))
        if not all(map(math.isfinite,[x,y,z,a,b,c,d])) or not .98<a*a+b*b+c*c+d*d<1.02:return
        return [x,z,y,math.degrees(math.atan2(2*(a*c+b*d),1-2*(a*a+b*b)))%360]
    except ValueError:return
state={'shots':[],'status':'Starting'}
def scan():
    try:
        files=sorted((e for e in os.scandir(folder) if e.name.lower().endswith(('.png','.jpg','.jpeg'))),key=lambda e:e.stat().st_mtime_ns,reverse=True)
        shots=[]
        for f in files:
            p=parse(f.name)
            if p:shots.append([f.stat().st_mtime_ns//1000000,*p])
            if len(shots)>=40:break
        state.update(shots=shots,status='Watching' if not files or shots else 'No coordinates found')
    except OSError:state.update(status='Folder unavailable',shots=[])

scenes={'factory_day':'factory','factory_night':'factory','customs':'customs','woods':'woods','rezerv_base':'reserve','shopping_mall':'interchange','lighthouse':'lighthouse','shoreline':'shoreline','city':'streets-of-tarkov','sandbox':'ground-zero','sandbox_high':'ground-zero','sandbox_start':'ground-zero','terminal':'terminal'}
paths=[Path(d+':/')/sub/'Logs' for d in 'DCGEF' for sub in ('SteamLibrary/steamapps/common/Escape from Tarkov/build','Program Files (x86)/Steam/steamapps/common/Escape from Tarkov/build','Battlestate Games/EFT','Battlestate Games/Escape from Tarkov')]
if len(sys.argv)>3 and '--test' in sys.argv: paths=[Path(sys.argv[3])]
logs=next((p for p in paths if p.is_dir()),None)
state.update(logs=bool(logs),raid=None)
logstamp=None
def detect():
    global logstamp
    if not logs:return
    try:
        dirs=sorted((p for p in logs.iterdir() if p.is_dir()),reverse=True)[:2]
        files=sorted((p for d in dirs for p in d.glob('*application*.log')),key=lambda p:p.stat().st_mtime_ns,reverse=True)
        if not files:return
        stamp=(files[0],files[0].stat().st_size)
        if stamp==logstamp:return
        logstamp=stamp
        for f in files[:3]:
            with f.open('rb') as stream:
                stream.seek(max(0,f.stat().st_size-1500000))
                hits=re.findall(rb'(?m)^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)[^\r\n]*?scene preset path:maps/([\w]+)\.bundle',stream.read())
            if hits:
                ts,key=hits[-1]
                key=key.decode().lower().removesuffix('_preset')
                state['raid']=[int(time.mktime(time.strptime(ts.decode(),'%Y-%m-%d %H:%M:%S')))*1000,scenes.get(key,'unsupported')]
                return
    except (ValueError,OSError):pass
scenes.update(end_of_line='end-of-the-line',end_of_the_line='end-of-the-line',factory_night='night-factory',sandbox_high='ground-zero-21')
import gallery,updater,supplement,releases
state.update(version=releases.VERSION,boot=os.environ.pop('RAIDSCOPE_RESTART',''),rollback=False)
pending=None
fallback=supplement.Fallback(ROOT)
pointer=ROOT/'active.txt'
data_dir=ROOT
if pointer.is_file() and pointer.read_text().strip() in ('data-a','data-b'):
    candidate=ROOT/pointer.read_text().strip()
    if all((candidate/f).is_file() for f in ['maps.json','quests.json','catalog.json','prices.json']):data_dir=candidate
questdata=json.loads((data_dir/'quests.json').read_bytes())
known=set(questdata)
def read_keys(directory):
    f=directory/'keyinfo.json'
    return json.loads((f if f.exists() else ROOT/'keyinfo.json').read_bytes())
keys=read_keys(data_dir)
events={}
state.update(progress=0,importing=bool(logs))
def import_session(directory):
    # Only use notifications recorded while the application explicitly reports PvE.
    modes=[]
    for f in sorted(directory.glob('*application_*.log')):
        for line in f.read_text(encoding='utf8',errors='replace').splitlines():
            if 'Session mode: ' in line:
                modes.append((line[:23],line.split('Session mode: ')[1].strip().lower()))
    if not any(mode=='pve' for _,mode in modes):return
    modes.sort()
    for f in sorted(directory.glob('*push-notifications_*.log')):
        data=f.read_text(encoding='utf8',errors='replace')
        for part in re.split(r'(?m)(?=^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}\|)',data):
            if '"templateId"' not in part or '{' not in part:continue
            if next((v for ts,v in reversed(modes) if ts<=part[:23]),None)!='pve':continue
            try:
                msg=json.JSONDecoder().raw_decode(part[part.index('{'):])[0]['message']
                fields=msg['templateId'].split()
                q,tag=fields[:2]
                status={(10,'description'):'Active',(11,'failMessageText'):'Failed',(12,'successMessageText'):'Completed'}.get((msg['type'],tag))
                if not status or not re.fullmatch('[a-f0-9]{24}',q):continue
                dt=int(msg['dt'])
                if dt>=events.get(q,[0])[0]:events[q]=[dt,status]
            except (KeyError,ValueError,TypeError,AttributeError):continue
def history_worker():
    if not logs:return
    stamps={}
    while True:
        try:
            dirs=sorted((d for d in logs.iterdir() if d.is_dir()),reverse=True)
            before=events.copy()
            for directory in (dirs if state['importing'] else dirs[:3]):
                try:
                    stamp=tuple((f.name,f.stat().st_size,f.stat().st_mtime_ns) for f in directory.glob('*push-notifications_*.log'))
                    if not stamp or stamps.get(directory)==stamp:continue
                    import_session(directory)
                    stamps[directory]=stamp
                except OSError:continue
            if events!=before or state['importing']:state['progress']+=1
            state['importing']=False
        except OSError:pass
        time.sleep(3)
def watch():
    stamp=None
    while True:
        try: current=folder.stat().st_mtime_ns
        except OSError:current=-1
        if current!=stamp:scan();stamp=current
        detect()
        time.sleep(.7)
refresh_lock=threading.Lock()
last=0
state.update(updating='',updated=int(pointer.stat().st_mtime) if data_dir!=ROOT else 0)
def perform_update():
    global data_dir,questdata,known,last,keys
    out=ROOT/('data-b' if data_dir.name=='data-a' else 'data-a')
    try:
        out.mkdir(exist_ok=True)
        updater.update(data_dir,out,lambda s:state.update(updating=s))
        newquests=json.loads((out/'quests.json').read_bytes())
        newkeys=read_keys(out)
        tmp=ROOT/'active.tmp'
        tmp.write_text(out.name)
        tmp.replace(pointer)
        data_dir=out
        keys=newkeys
        questdata=newquests
        known=set(newquests)
        gallery.cache.clear()
        gallery.rooms.clear()
        state.update(updated=int(time.time()),importing=bool(logs))
        last=0
        return True
    except Exception as e:
        print('Update failed:',e,flush=True)
        return False
    finally:state['updating']=''
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        global pending
        if self.headers.get('Origin')!=URL or self.headers.get('Host')!=URL[7:]:return self.send_error(403)
        if self.path.startswith('/link/'):
            q=self.path[6:]
            if q not in fallback.tasks(events,known):return self.send_error(404)
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=500:return self.send_error(400)
            title=self.rfile.read(n).decode('utf8','replace').strip()
            if not title or not fallback.resolve(q,title):return self.send_error(422)
            state['progress']+=1
            self.send_response(204);self.end_headers();return
        if self.path!='/update':return self.send_error(404)
        if not refresh_lock.acquire(False):return self.send_error(409)
        state.update(rollback=False)
        try:
            result={'data':perform_update(),'app':'GitHub check failed'}
            try:
                state.update(updating='Checking GitHub releases')
                release=releases.latest()
                if not release:result['app']='RaidScope '+releases.VERSION+' is current'
                elif not getattr(sys,'frozen',False) or Path(sys.executable).name.lower()!='raidscope.exe':
                    result['app']='Version '+release[0]+' available · Update source manually'
                else:
                    version,asset=release
                    state.update(updating='Downloading and verifying RaidScope '+version)
                    result['app']='App upgrade failed · Current version retained'
                    stage=releases.prepare(ROOT,asset)
                    result.update(restart=version,app='Restarting RaidScope')
                    pending=(stage,version)
            except Exception as exc:print('App update:',exc,flush=True)
            data=json.dumps(result).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        finally:
            state.update(updating='')
            if pending:self.server.shutdown()
            else:refresh_lock.release()
    def do_GET(self):
        global last
        if self.headers.get('Host')!=URL[7:] or self.headers.get('Sec-Fetch-Site','none') not in ('none','same-origin'):return self.send_error(403)
        k=self.path[1:] or 'index.html'
        mime='application/json'
        if k=='shots':data=json.dumps(state).encode()
        elif k=='keyinfo.json':data=json.dumps(keys).encode()
        elif k.startswith('room/') and k[5:] in keys:
            data=json.dumps(gallery.room(keys[k[5:]][0])).encode()
        elif k=='chain':data=json.dumps(supplement.chain).encode()
        elif k=='fallback':data=json.dumps(fallback.tasks(events,known)).encode()
        elif k.startswith('guide/'):
            task=questdata.get(k[6:]) or supplement.chain.get(k[6:]) or fallback.tasks(events,known).get(k[6:])
            if not task:return self.send_error(404)
            result=gallery.photos(task.get('link'))
            data=json.dumps(result or task.get('gallery',[])).encode()
        elif k=='progress':data=json.dumps(events.copy()).encode()
        elif k=='refresh':
            with refresh_lock:
                if time.time()-last<300:return self.send_error(429)
                try:
                    with urllib.request.urlopen(urllib.request.Request('https://json.tarkov.dev/pve/prices',headers={'User-Agent':'RaidScope/1.0','Accept':'application/json'}),timeout=12) as f:
                        prices=json.load(f)['data']['prices']
                    data=json.dumps({i:p['RUB'] for i,p in prices.items() if 'RUB' in p}).encode()
                    if len(data)<10000:raise ValueError()
                    tmp=data_dir/'prices.tmp'
                    tmp.write_bytes(data);tmp.replace(data_dir/'prices.json')
                    last=time.time()
                except Exception:return self.send_error(502)
        elif k in ('index.html','catalog.json','maps.json','prices.json','quests.json') or re.fullmatch('[a-z-]+[.]svg',k) and (ROOT/k).is_file():
            data=((ROOT if k=='index.html' else data_dir)/k).read_bytes()
            if k.endswith('.html'):mime='text/html; charset=utf-8'
            if k.endswith('.svg'):mime='image/svg+xml'
        else:return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',mime)
        if mime=='image/svg+xml':self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'")
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers();self.wfile.write(data)
if __name__=='__main__':
    srv=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    scan();detect()
    threading.Thread(target=history_worker,daemon=True).start()
    threading.Thread(target=fallback.worker,args=(events,state,lambda:known),daemon=True).start()
    threading.Thread(target=watch,daemon=True).start()
    print('RaidScope  |  '+URL+'\nWatching '+str(folder)+'\nClose this window to stop.')
    if '--test' not in sys.argv and not state['boot']:webbrowser.open(URL)
    while True:
        srv.serve_forever()
        srv.server_close()
        if not pending:break
        try:
            releases.install(ROOT,pending[0],URL,pending[1])
            break
        except Exception as exc:
            print('Upgrade failed:',exc,flush=True)
            pending=None
            state.update(rollback=True)
            refresh_lock.release()
            srv=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)




