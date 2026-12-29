from html.parser import HTMLParser
from urllib.parse import urlparse,unquote,quote
import json,re,time,urllib.request,threading
class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.gallery=[]
        self.heading=''
        self.guide=False
        self.box=False
        self.link=''
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='span' and 'mw-headline' in a.get('class',''):
            self.heading=a.get('id','').replace('_',' ')
            if self.heading.lower() in ('guide','walkthrough'):self.guide=True
        if tag=='li':self.box='gallerybox' in a.get('class','')
        if tag=='figure':self.box=True
        if tag=='a':self.link=a.get('href','')
        if tag!='img' or not self.box:return
        for url in [self.link,a.get('data-src',''),a.get('src','')]:
            if not url.startswith('https://static.wikia.nocookie.net/escapefromtarkov_gamepedia/images/'):continue
            if not re.search(r'\.(png|jpe?g|webp)(?:/|\?|$)',url,re.I):continue
            url=re.sub(r'/scale-to-width-down/\d+','',url)
            self.gallery.append(dict(url=url,caption=a.get('alt','')[:150],area=self.heading[:100],guide=self.guide))
            self.box=False
            break
    def handle_endtag(self,tag):
        if tag in ('li','figure'):self.box=False
        if tag=='a':self.link=''
def parse(html):
    g=Gallery()
    g.feed(html)
    return [p for p in g.gallery if p['guide']] or g.gallery
cache={}
lock=threading.Lock()
def photos(link):
    page=urlparse(link or '')
    if page.hostname!='escapefromtarkov.fandom.com' or not page.path.startswith('/wiki/'):return []
    name=quote(unquote(page.path[6:]),safe='')
    with lock:
        if name in cache and time.time()<cache[name][0]:return cache[name][1]
        url='https://escapefromtarkov.fandom.com/api.php?action=parse&page='+name+'&prop=text&format=json'
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'RaidScope/1.0','Accept':'application/json'})
            with urllib.request.urlopen(req,timeout=7) as f:
                result=parse(json.loads(f.read(4000000))['parse']['text']['*'])
            cache[name]=(time.time()+3600,result)
            return result
        except (OSError,ValueError,KeyError,TypeError):
            cache[name]=(time.time()+60,None)
            return None

# Only the wiki's room contents section is eligible, never the key's own spawn list.
rooms={}
def parse_room(source):
    import html
    result={'items':[],'photo':None}
    section=re.search(r'id="Behind_the_[Ll]ock[^"]*".*?</h[23]>(.*?)(?=<h2\b|<table\b|<div class="navbox|$)',source,re.S)
    if not section:return result
    body=section.group(1)
    for tag in re.finditer(r'<(?:li|p)>(.*?)(?=</li>|</p>|<ul\b|<ol\b)',body,re.S):
        content=tag.group(1)
        if 'gallery' in content:continue
        line=' '.join(html.unescape(re.sub(r'<[^>]*>','',content)).split())
        if not line or len(line)>255 or line in result['items']:continue
        result['items'].append(line)
    photos=parse(body)
    result['photo']=next((p['url'] for p in photos if 'map' not in p['caption'].lower()),None)
    return result

def room(link):
    page=urlparse(link or '')
    if page.hostname!='escapefromtarkov.fandom.com' or not page.path.startswith('/wiki/'):return {}
    name=quote(unquote(page.path[6:]),safe='')
    if name in rooms and rooms[name][0]>time.time():return rooms[name][1]
    url='https://escapefromtarkov.fandom.com/api.php?action=parse&page='+name+'&prop=text&format=json'
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'RaidScope/1.0','Accept':'application/json'})
        with urllib.request.urlopen(req,timeout=9) as f:
            result=parse_room(json.loads(f.read(4000000))['parse']['text']['*'])
        rooms[name]=(time.time()+3600,result)
        return result
    except (OSError,ValueError,KeyError,TypeError):
        return {'offline':True}
