import json,math,re,time,threading,sys,webbrowser,os,urllib.request
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
ROOT=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
PORT=47832 if '--test' in sys.argv else 47831
URL=f'http://127.0.0.1:{PORT}'
# User paths are private and never included in a release or sent to a data provider.
TEST='--test' in sys.argv
BUNDLE=Path(getattr(sys,'_MEIPASS',ROOT))
CONFIG=(ROOT if TEST else Path(os.environ.get('LOCALAPPDATA',Path.home()))/'RaidScope')/'folders.json'
def documents():
    if os.name=='nt':
        import ctypes
        path=ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,path)==0:return Path(path.value)
    return Path.home()/'Documents'

def pick_directory(title):
    if os.name!='nt':raise ValueError('Enter the absolute folder path instead.')
    import ctypes as c
    from ctypes import wintypes as w
    class Browse(c.Structure):
        _fields_=[('owner',w.HWND),('root',c.c_void_p),('display',w.LPWSTR),('title',w.LPCWSTR),
                  ('flags',w.UINT),('callback',c.c_void_p),('param',w.LPARAM),('image',c.c_int)]
    shell=c.WinDLL('shell32')
    ole=c.WinDLL('ole32')
    shell.SHBrowseForFolderW.restype=c.c_void_p
    shell.SHGetPathFromIDListW.argtypes=[c.c_void_p,w.LPWSTR]
    ole.CoTaskMemFree.argtypes=[c.c_void_p]
    init=ole.CoInitializeEx(None,2)
    item=None
    try:
        display=c.create_unicode_buffer(32768)
        dialog=Browse(None,None,c.cast(display,w.LPWSTR),title,0x51,None,0,0)
        item=shell.SHBrowseForFolderW(c.byref(dialog))
        if not item:return ''
        if not shell.SHGetPathFromIDListW(item,display):raise ValueError('Choose a local folder.')
        return display.value
    finally:
        if item:ole.CoTaskMemFree(item)
        if init in (0,1):ole.CoUninitialize()

def read_config():
    try:
        data=json.loads(CONFIG.read_bytes())
        return {k:v for k,v in data.items() if k in ('shots','logs','images') and isinstance(v,str) and v}
    except (OSError,ValueError,AttributeError):return {}

settings=read_config()
location_lock=threading.RLock()
picker_lock=threading.Lock()
default_shots=documents()/'Escape from Tarkov'/'Screenshots'
if len(sys.argv)>1 and sys.argv[1]!='--test':default_shots=Path(sys.argv[1]).absolute()
folder=Path(settings.get('shots',default_shots))
images=Path(settings['images']) if settings.get('images') else None
STANDARD={n+'.svg' for n in 'customs factory ground-zero interchange lighthouse reserve shoreline streets-of-tarkov terminal woods'.split()}
PLANS={'eol-'+n+'.svg' for n in 'depot control terragroup residential medical upper'.split()}
REFS={'lighthouse-reference.png','eol-reference.png'}
ART=STANDARD|PLANS|REFS
def local_image(name):
    if name not in ART:return None
    for base in (images,data_dir,ROOT,BUNDLE):
        if not base:continue
        f=base/name
        try:
            if f.is_file() and not f.is_symlink() and f.stat().st_size<=50000000:return f
        except OSError:continue
    return None

def available(p):
    if not p:return False
    try:
        with os.scandir(p):return True
    except OSError:return False

def common_locations():
    choices={k:[] for k in ('shots','logs','images')}
    seen=set()
    def offer(kind,label,path):
        key=(kind,path)
        if key in seen:return
        seen.add(key)
        choices[kind].append(dict(label=label,path=str(path),exists=available(path)))
    home=Path.home()
    for name,base in [('Windows Documents',documents()),('Local Documents',home/'Documents'),
                      ('OneDrive',Path(os.environ.get('OneDrive') or home/'OneDrive')/'Documents')]:
        offer('shots',name,base/'Escape from Tarkov'/'Screenshots')
    offer('shots','Pictures',home/'Pictures'/'Screenshots')
    for p in typical_logs:
        if not available(p) and p.drive not in ('C:','D:'):continue
        offer('logs','Steam' if 'steamapps' in str(p) else 'Battlestate Games',p)
    if logs:offer('logs','Current game logs',logs)
    if any((ROOT/name).is_file() for name in ART):offer('images','RaidScope installation',ROOT)
    if data_dir!=BUNDLE:offer('images','Updated maps',data_dir)
    offer('images','Custom map folder',documents()/'RaidScope'/'Maps')
    offer('images','Extracted download',home/'Downloads'/'RaidScope')
    for entries in choices.values():entries.sort(key=lambda x:not x['exists'])
    return choices

def location_info():
    with location_lock:
        found={n for n in ART if local_image(n)}
        return dict(saved=settings,shots=str(folder),logs=str(logs or ''),images=str(images or ''),
            shotsOK=available(folder),logsOK=available(logs),imagesOK=not images or available(images),
            missing=sorted(STANDARD-found),plans=len(PLANS&found),references=sorted(REFS&found),
            formats=sorted(ART),status=state['status'],common=common_locations())

def configure(values):
    global folder,logs,images,logstamp,settings
    if not isinstance(values,dict):raise ValueError('Invalid folder choices.')
    clean={}
    for k,label in [('shots','Screenshots'),('logs','Logs'),('images','Map images')]:
        raw=values.get(k,'')
        if not isinstance(raw,str):raise ValueError('Invalid path.')
        raw=raw.strip().strip('"')
        if not raw:continue
        path=Path(raw).expanduser()
        if not path.is_absolute() or (os.name=='nt' and not re.match(r'^[a-zA-Z]:[\\/]',str(path))):
            raise ValueError(label+' needs a full local folder path.')
        if not available(path):raise ValueError(label+' folder is missing or unreadable.')
        if k=='logs':
            if (path/'Logs').is_dir():path=path/'Logs'
            if any(path.glob('*application*.log')):path=path.parent
            if any(path.iterdir()) and not any(d.is_dir() and (d.name.startswith('log_') or any(d.glob('*application*.log'))) for d in path.iterdir()):
                raise ValueError('Choose Tarkov’s Logs folder containing the log_ session folders.')
        if k=='images' and not any((path/n).is_file() for n in ART):
            raise ValueError('No matching map images. See the file names below.')
        clean[k]=str(path)
    with location_lock:
        CONFIG.parent.mkdir(parents=True,exist_ok=True)
        tmp=CONFIG.with_suffix('.tmp')
        tmp.write_text(json.dumps(clean),encoding='utf8')
        tmp.replace(CONFIG)
        settings=clean
        folder=Path(clean.get('shots',default_shots))
        images=Path(clean['images']) if 'images' in clean else None
        selected=Path(clean['logs']) if 'logs' in clean else next((p for p in paths if available(p)),None)
        if selected!=logs:
            logs=selected
            events.clear()
            logstamp=None
            state.update(raid=None,logs=bool(logs),importing=bool(logs),progress=state['progress']+1)
            detect()
        scan()
    return location_info()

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
typical_logs=paths.copy()
if len(sys.argv)>3 and '--test' in sys.argv: paths=[Path(sys.argv[3])]
logs=Path(settings['logs']) if 'logs' in settings else next((p for p in paths if available(p)),None)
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
required=['maps.json','quests.json','catalog.json','prices.json','keyinfo.json']
data_dir=ROOT if all((ROOT/f).is_file() for f in required) else BUNDLE
if pointer.is_file() and pointer.read_text().strip() in ('data-a','data-b'):
    candidate=ROOT/pointer.read_text().strip()
    if all((candidate/f).is_file() for f in ['maps.json','quests.json','catalog.json','prices.json']):data_dir=candidate
if not all((data_dir/n).is_file() for n in required):
    selected=pick_directory('Choose the extracted RaidScope folder containing maps.json and quests.json')
    if not selected or not all((Path(selected)/n).is_file() for n in required):sys.exit('Extract the complete RaidScope release and try again.')
    data_dir=Path(selected)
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
    stamps={}
    previous=None
    while True:
        try:
            current=logs
            if not current:
                time.sleep(1)
                continue
            if previous!=current:
                previous=current
                stamps={}
            dirs=sorted((d for d in current.iterdir() if d.is_dir()),reverse=True)
            before=events.copy()
            for directory in (dirs if state['importing'] else dirs[:3]):
                try:
                    stamp=tuple((f.name,f.stat().st_size,f.stat().st_mtime_ns) for f in directory.glob('*push-notifications_*.log'))
                    if not stamp or stamps.get(directory)==stamp:continue
                    with location_lock:
                        if current!=logs:break
                        import_session(directory)
                        stamps[directory]=stamp
                except OSError:continue
            with location_lock:
                if current!=logs:continue
                if events!=before or state['importing']:state['progress']+=1
                state['importing']=False
                state['logs']=True
        except OSError:
            state['logs']=False
        time.sleep(3)
def watch():
    stamp=None
    while True:
        try: current=folder.stat().st_mtime_ns
        except OSError:current=-1
        with location_lock:
            if current!=stamp:scan();stamp=current
            detect()
        time.sleep(.7)
refresh_lock=threading.Lock()
last=0
state.update(updating='',updated=int(pointer.stat().st_mtime) if pointer.is_file() and data_dir.name in ('data-a','data-b') else 0)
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
    def reply(self,value,code=200):
        body=json.dumps(value).encode()
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_POST(self):
        global pending
        if self.headers.get('Origin')!=URL or self.headers.get('Host')!=URL[7:]:return self.send_error(403)
        if self.path in ('/folders','/browse'):
            try:
                n=int(self.headers.get('Content-Length',0))
                if not 0<n<=16384:raise ValueError('Invalid folder request.')
                values=json.loads(self.rfile.read(n))
                if self.path=='/folders':return self.reply(configure(values))
                titles={'shots':'Choose Escape from Tarkov screenshots','logs':'Choose Tarkov Logs or its game folder','images':'Choose a folder of RaidScope map images'}
                if not isinstance(values,str) or values not in titles:raise ValueError('Unknown folder type.')
                if not picker_lock.acquire(False):return self.reply({'error':'A folder window is already open.'},409)
                try:return self.reply({'path':pick_directory(titles[values])})
                finally:picker_lock.release()
            except ValueError as e:return self.reply({'error':str(e)},400)
            except (RuntimeError,OSError):return self.reply({'error':'Cannot access that folder or save preferences. Check permissions.'},400)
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
                    result['app']='Version '+release[0]+' available Â· Update source manually'
                else:
                    version,asset=release
                    state.update(updating='Downloading and verifying RaidScope '+version)
                    result['app']='App upgrade failed Â· Current version retained'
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
        if k=='folders':return self.reply(location_info())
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
        elif k in ART:
            f=local_image(k)
            if not f:return self.send_error(404)
            mime='image/png' if k in REFS else 'image/svg+xml'
            try:data=f.read_bytes()
            except OSError:return self.send_error(404)
        elif k in ('index.html','catalog.json','maps.json','prices.json','quests.json'):
            base=(ROOT if (ROOT/k).exists() else BUNDLE) if k=='index.html' else data_dir
            data=(base/k).read_bytes()
            if k.endswith('.html'):mime='text/html; charset=utf-8'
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




