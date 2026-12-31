"""Windows release checks and reversible application upgrades."""
import hashlib,io,json,os,re,secrets,shutil,subprocess,sys,tempfile,time,urllib.request,zipfile
from pathlib import Path

VERSION='1.5.0'
API='https://api.github.com/repositories/1517221973/releases/latest'
BASE='https://github.com/kewlguynick/RaidScope/releases/download/'
ASSET='RaidScope-Windows.zip'
PROGRAM='RaidScope.exe'
FILES='RaidScope.exe index.html server.py supplement.py gallery.py updater.py releases.py README.txt Start.cmd'.split()
LIMIT=64*1024*1024

def download(url,limit):
    req=urllib.request.Request(url,headers={'User-Agent':'RaidScope/'+VERSION})
    with urllib.request.urlopen(req,timeout=25) as r:
        if not r.geturl().startswith('https://'):raise ValueError('HTTPS required')
        data=r.read(limit+1)
    if len(data)>limit:raise ValueError('Download exceeds size limit')
    return data

def latest():
    release=json.loads(download(API,1024*1024))
    tag=release['tag_name']
    if release.get('draft') or release.get('prerelease') or not re.fullmatch(r'v\d+\.\d+\.\d+',tag):
        raise ValueError('Not a stable version')
    if tuple(map(int,tag[1:].split('.')))<=tuple(map(int,VERSION.split('.'))):return None
    asset=next(a for a in release['assets'] if a['name']==ASSET)
    if (asset['browser_download_url']!=BASE+tag+'/'+ASSET or asset['state']!='uploaded'
            or not 0<asset['size']<=LIMIT or not re.fullmatch('sha256:[0-9a-f]{64}',asset.get('digest') or '')):
        raise ValueError('Invalid release metadata')
    return tag[1:],asset

def prepare(root,asset):
    data=download(asset['browser_download_url'],asset['size'])
    if len(data)!=asset['size'] or 'sha256:'+hashlib.sha256(data).hexdigest()!=asset['digest']:
        raise ValueError('Release digest mismatch')
    stage=Path(tempfile.mkdtemp(prefix='.raid-update-',dir=root))
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=z.namelist()
            for name in FILES:
                path='RaidScope/'+name
                if names.count(path)!=1 or not 0<z.getinfo(path).file_size<=LIMIT:
                    raise ValueError('Incomplete release')
                # Only install fixed application filenames. Never unpack paths from the archive.
                (stage/name).write_bytes(z.read(path))
        return stage
    except Exception:
        shutil.rmtree(stage,ignore_errors=True)
        raise

def start(root,url,version):
    nonce=secrets.token_hex(16)
    env=dict(os.environ,PYINSTALLER_RESET_ENVIRONMENT='1',RAIDSCOPE_RESTART=nonce)
    proc=subprocess.Popen([str(root/PROGRAM),*sys.argv[1:]],env=env)
    try:
        for _ in range(100):
            if proc.poll() is not None:raise RuntimeError('New app exited')
            try:
                with urllib.request.urlopen(url+'/shots',timeout=.4) as r:state=json.load(r)
                if state.get('boot')==nonce and state.get('version')==version:return
            except (OSError,ValueError):pass
            time.sleep(.25)
        raise RuntimeError('New app did not start')
    except Exception:
        if proc.poll() is None:
            subprocess.run([str(Path(os.environ['SystemRoot'])/'System32/taskkill.exe'),'/T','/F','/PID',str(proc.pid)],capture_output=True)
            proc.wait(timeout=10)
        raise

def install(root,stage,url,version):
    backup=stage/'previous'
    backup.mkdir()
    replaced=[]
    try:
        for name in FILES:
            dest=root/name
            if dest.is_symlink():raise ValueError('Unexpected symlink')
            if dest.exists():dest.replace(backup/name)
            replaced.append(name)
            (stage/name).replace(dest)
        start(root,url,version)
    except Exception:
        for name in reversed(replaced):
            dest=root/name
            if dest.exists():dest.replace(stage/name)
            if (backup/name).exists():(backup/name).replace(dest)
        shutil.rmtree(stage,ignore_errors=True)
        raise
    # Windows keeps the original executable locked until this process exits.
    print('Previous application files retained in',backup,flush=True)
