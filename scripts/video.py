"""Rcola video client. Python 3.10+, no external dependencies."""
import argparse, json, mimetypes, os, re, sys, tempfile, time, uuid
from pathlib import Path
from decimal import Decimal
from http.client import HTTPException
from urllib import request, error, parse
ROOT=Path(__file__).resolve().parents[1]
H3='xysnai-minimax-h3'
MUSE='muse-video-2.0-A'
EDIT='muse-video-2.0-edit-A'
EXT='muse-video-2.0-extend-A'
SD='seedance2.5-A'
WAN='wan3.0'
KL='kling4.5-A'
# default seconds, allowed seconds, default resolution, media limits, public base rates
RULES={
 'seedance2.0-A':(4,(4,15),'480p',(9,3,3),{'480p':.36,'720p':.60,'1080p':(1.10,1.44)}),
 SD:(4,(4,30),'480p',(30,10,10),{'480p':.42,'720p':.78,'1080p':(1.2,1.68),'4k':(2.91,4.08)}),
 'seedance2.6-A':(4,(4,30),'720p',(30,10,10),{'720p':(.68,.84),'1080p':(2.10,2.64),'4k':(3.26,4.08)}),
 'seedance2.6-flash-A':(4,(4,30),'720p',(10,5,5),{'720p':(.24,.30),'1080p':(.60,.75)}),
 'happywan':(4,(4,45),'480p',(50,10,10),{'480p':.18,'720p':.33,'1080p':.55}),
 'happywan-nv':(4,(4,45),'480p',(50,0,10),{'480p':.09,'720p':.27,'1080p':.41}),
 'happywan-fixed-nv':(4,(4,45),'480p',(50,0,10),{'480p':4.3,'720p':9,'1080p':16}),
 H3:(4,(4,15),'480p',(1,0,0),{'480p':.08,'720p':.12,'1080p':.22,'2k':.28,'4k':.35}),
 WAN:(5,(5,30),'720p',(10,0,5),{'480p':.45,'720p':.8,'1080p':1.6}),
 KL:(5,(5,5),'480p',(0,0,0),{'480p':.28,'1080p':.8}),
 MUSE:(5,(5,5),'720p',(0,0,0),{'720p':.06}),
 EDIT:(5,(1,30),'720p',(0,1,0),{'720p':.06}),
 EXT:(5,(1,30),'720p',(0,1,0),{'720p':.06})}
MEDIA=('image','video','audio')
class StopRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args): return None
OP=request.build_opener(StopRedirect())
class Transient(Exception):pass
def need(ok,text):
    if not ok:raise ValueError(text)
def emit(x):print(json.dumps(x,ensure_ascii=False),flush=True)
def valid_url(s):
    u=parse.urlsplit(s);need(u.scheme=='https' and u.hostname and not u.username and not u.password and not u.fragment and not re.search(r'\s',s),'素材需为 HTTPS 直链');return s
def config():
    f=ROOT/'.env';env={}
    if f.is_file():
        for line in f.read_text(encoding='utf-8-sig').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                k,v=line.split('=',1);env[k.strip()]=v.strip().strip('"\'')
    base=os.environ.get('RCOLA_BASE_URL',env.get('RCOLA_BASE_URL','https://api.rcolaapi.top')).strip().rstrip('/').removesuffix('/v1')
    key=os.environ.get('RCOLA_API_KEY',env.get('RCOLA_API_KEY','')).strip()
    need(base=='https://api.rcolaapi.top','此版本仅连接 Rcola 官方 API 根地址');need(key and not re.search(r'\s',key),'请在本机设置 RCOLA_API_KEY');return base,key
def http(cfg,method,path,data=None,ctype='application/json',timeout=60):
    base,key=cfg;req=request.Request(base+path,method=method,data=data,headers={'Authorization':'Bearer '+key,'Content-Type':ctype})
    try:return OP.open(req,timeout=timeout)
    except error.HTTPError as e:
        code=e.code;e.close();msg=f'HTTP {code} {method} {path.split("?")[0]}'
        if code in (408,429,500,502,503,504,524):raise Transient(msg) from None
        raise ValueError(msg) from None
    except (error.URLError,TimeoutError,ConnectionError,HTTPException) as e:raise Transient(type(e).__name__) from None
def api(cfg,path,body=None,ctype='application/json'):
    data=json.dumps(body,ensure_ascii=False).encode() if isinstance(body,dict) else body
    with http(cfg,'POST' if data is not None else 'GET',path,data,ctype,180 if data is not None else 40) as r:j=json.load(r)
    need(isinstance(j,dict),'响应不是 JSON 对象');return j
def upload(cfg,kind,name):
    if name.startswith('https://'):return valid_url(name)
    f=Path(name);mime=mimetypes.guess_type(f.name)[0] or '';need(mime.startswith(kind+'/'),'文件格式与素材类型不符');need(f.is_file() and 0<f.stat().st_size<=100*1024**2,'请检查素材路径，单个本地文件客户端上限 100 MiB')
    if cfg is None:return 'https://media.example.org/'+kind+f.suffix
    boundary='Rcola'+uuid.uuid4().hex;header=f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{kind}{f.suffix}"\r\nContent-Type: {mime}\r\n\r\n'
    data=header.encode()+f.read_bytes()+f'\r\n--{boundary}--\r\n'.encode();return valid_url(api(cfg,'/v1/media/upload',data,'multipart/form-data; boundary='+boundary).get('url',''))
def plan(a,cfg=None):
    m=a.model;mode=a.mode
    if m==MUSE and mode!='generate':m=EDIT if mode=='edit' else EXT
    if m in (EDIT,EXT):
        expected='edit' if m==EDIT else 'extend';need(mode in ('generate',expected),'模式和模型不匹配');mode=expected
    default,(lo,hi),res,limits,rates=RULES[m];sec=default if a.seconds is None else a.seconds;res=(a.resolution or res).lower();ratio=a.ratio or '16:9'
    need(a.prompt.strip() and len(a.prompt.encode())<=65536,'提示词不能为空，客户端最多 65536 UTF-8 字节');need(lo<=sec<=hi,f'本客户端 {m} 支持 {lo}–{hi} 秒');need(res in rates,'分辨率可选：'+','.join(rates));need(ratio in ('16:9','9:16','1:1','4:3','3:4','21:9'),'画幅不支持')
    if m in (KL,MUSE,EDIT,EXT):need(ratio=='16:9','试用配置仅开放 16:9')
    if m==H3:need(ratio in ('16:9','9:16') and not(res in ('2k','4k') and a.ratio),'H3 高分辨率不支持显式方向；其余选 16:9 或 9:16')
    for k,n in zip(MEDIA,limits):need(len(getattr(a,k))<=n,f'{m} 的 {k} 上限为 {n}')
    if mode!='generate':
        need(m in (SD,'seedance2.6-A','seedance2.6-flash-A',EDIT,EXT),'此模型不支持编辑或延长');need(a.seconds is not None and len(a.video)==1 and not a.image and not a.audio,'编辑/延长需指定 --seconds 和一条 --video，不混用其他素材')
    if m in (KL,MUSE,EDIT,EXT) and cfg:need(a.experimental,'该模式仅完成本地验证，确认使用试用线路后加 --experimental')
    if m==H3 and a.image and not a.image[0].startswith('https://'):need(Path(a.image[0]).stat().st_size<=20*1024**2,'H3 本地图片上限 20 MiB')
    rate=rates[res];rate=rate[int(bool(a.video))] if isinstance(rate,tuple) else rate;cost=Decimal(str(rate))*(1 if m=='happywan-fixed-nv' else sec)
    b={'model':m,'prompt':a.prompt,'seconds':sec};refs=[]
    for kind in MEDIA:
        for name in getattr(a,kind):refs.append({'type':kind,'role':'reference_'+kind if m==WAN else 'reference','source':upload(cfg,kind,name)})
    if m==H3:
        dim={'480p':'864x480','720p':'1376x768','1080p':'1920x1088','2k':'2K','4k':'4K'}[res];b['size']='x'.join(reversed(dim.split('x'))) if ratio=='9:16' else dim
        if refs:b['input_reference']=refs[0]['source']
    else:
        b.update(resolution=res,aspect_ratio=ratio)
        if mode!='generate' and m not in (EDIT,EXT):b.update(task_mode=mode,duration=b.pop('seconds'));refs[0].pop('role')
        if refs:b['references']=refs
    return b,format(cost,'.2f')
def taskpath(t):
    need(re.fullmatch(r'task_[A-Za-z0-9_-]{1,160}',t),'请填写本站原任务 ID');return '/v1/videos/'+t
def receipt(path,state):
    with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=path.parent,delete=False) as f:json.dump(state,f,ensure_ascii=False);tmp=f.name
    os.replace(tmp,path)
def download(cfg,t,out):
    need(not out.exists(),'输出文件已存在');out.parent.mkdir(parents=True,exist_ok=True)
    for i in range(3):
        tmp=None
        try:
            with http(cfg,'GET',taskpath(t)+'/content',timeout=300) as r:
                if r.status!=200:raise Transient('需要完整 MP4 响应')
                with tempfile.NamedTemporaryFile(dir=out.parent,suffix='.part',delete=False) as f:
                    tmp=Path(f.name);head=r.read(12)
                    if len(head)!=12 or head[4:8]!=b'ftyp':raise Transient('MP4 文件头异常')
                    f.write(head)
                    while data:=r.read(262144):f.write(data)
                    if r.headers.get('Content-Length') not in (None,str(f.tell())):raise Transient('文件不完整')
            need(not out.exists(),'文件已存在');os.link(tmp,out);emit({'id':t,'out':str(out.resolve()),'bytes':out.stat().st_size});return
        except (Transient,TimeoutError,ConnectionError,HTTPException):
            if i==2:raise ValueError('下载未完成，仅重试 download '+t)
            time.sleep(5*(i+1))
        finally:
            if tmp:tmp.unlink(missing_ok=True)
def status(cfg,t):
    j=api(cfg,taskpath(t));v={k:j[k] for k in ('id','model','status','progress','created_at','completed_at') if k in j};need(v.get('status') in ('queued','in_progress','completed','failed'),'未识别的任务状态，请查原任务');emit(v);return v['status']
def wait(cfg,t,out,timeout,once=False):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        try:state=status(cfg,t)
        except (Transient,TimeoutError,ConnectionError,HTTPException):
            if once:raise
            state='pending'
        if state=='completed':return download(cfg,t,out)
        if state=='failed':raise ValueError('任务失败，保留原 ID 排查：'+t)
        if once:raise ValueError('未完成，使用 wait '+t)
        time.sleep(min(8,max(0,deadline-time.monotonic())))
    emit({'id':t,'event':'wait_timeout','resume':'wait '+t});return 2
def cli():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True);sub.add_parser('models');gen=sub.add_parser('generate');gen.add_argument('--model',choices=RULES,required=True);gen.add_argument('--prompt',required=True);gen.add_argument('--seconds',type=int);gen.add_argument('--resolution');gen.add_argument('--ratio','--aspect-ratio');gen.add_argument('--mode',choices=['generate','edit','extend'],default='generate');gen.add_argument('--experimental',action='store_true');gen.add_argument('--dry-run',action='store_true');gen.add_argument('--submit-only',action='store_true')
    for k in MEDIA:gen.add_argument('--'+k,action='append',default=[])
    for cmd in ['generate','status','wait','resume','download']:
        q=gen if cmd=='generate' else sub.add_parser(cmd)
        if cmd!='generate':q.add_argument('id')
        q.add_argument('--out');q.add_argument('--timeout',type=int,default=3600)
    return p.parse_args()
def main():
    a=cli();need(getattr(a,'timeout',1)>0,'timeout 必须大于 0')
    if a.cmd=='generate':
        b,cost=plan(a);emit({'model':b['model'],'estimated_USD':cost,'trial':b['model'] in (KL,MUSE,EDIT,EXT)})
        if a.dry_run:
            if 'input_reference' in b:b['input_reference']='[image]'
            for r in b.get('references',[]):r['source']='[media]'
            b['prompt']='[redacted]';emit(b);return
    cfg=config()
    if a.cmd in ('models','generate'):
        allowed={z.get('id') for z in api(cfg,'/v1/models').get('data',[]) if isinstance(z,dict)}
        if a.cmd=='models':emit(sorted(allowed.intersection(RULES)));return
        need(b['model'] in allowed,'当前 Rcola 密钥未列出此型号，请核对分组与权限')
        out=Path(a.out or ('video-'+uuid.uuid4().hex[:10]+'.mp4')).resolve();out.parent.mkdir(parents=True,exist_ok=True);file=out.with_suffix('.task.json');need(not out.exists() and not file.exists(),'输出文件或回执已存在，请换名或续查');state={'model':b['model'],'out':str(out),'phase':'preparing'}
        with file.open('x',encoding='utf8') as f:json.dump(state,f)
        emit({'receipt':str(file)});b,_=plan(a,cfg);state['phase']='submitting';receipt(file,state)
        try:
            reply=api(cfg,'/v1/videos',b);t=reply.get('id') or reply.get('task_id');need(isinstance(t,str),'未返回任务 ID');taskpath(t)
        except Exception as ex:raise ValueError('未确认提交结果，请先查任务记录，勿重提。'+(str(ex) if type(ex) in (Transient,ValueError) else type(ex).__name__)) from None
        emit({'id':t});state.update(phase='submitted',id=t);receipt(file,state)
        if a.submit_only:return
    else:
        if a.cmd=='resume':
            j=json.loads(Path(a.id).read_text(encoding='utf8'));t=j.get('id');need(bool(t),'回执没有 ID，先核对站点记录，勿重提');out=Path(a.out or Path(j['out']).name)
        else:t=a.id;taskpath(t);out=Path(a.out or t+'.mp4')
        if a.cmd=='status':status(cfg,t);return
    return wait(cfg,t,out,a.timeout,a.cmd=='download')
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,Transient,OSError,HTTPException,KeyError) as e:
        print(str(e) if type(e) in (ValueError,Transient) else type(e).__name__,file=sys.stderr);sys.exit(1)
