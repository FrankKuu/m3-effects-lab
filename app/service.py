"""Loopback service shared by the desktop window and the MCP adapter."""
from __future__ import annotations
import base64
import io
import json
import mimetypes
import queue
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from .m3file import M3File, SCHEMA, ROOT
from .library import ReferenceLibrary
from .textures import TextureResolver
from .studio import Studio


class Service:
    def __init__(self, work_root=None):
        self.work_root = Path(work_root or ROOT).resolve()
        self.library = ReferenceLibrary(self.work_root)
        self.studio = Studio(self.work_root, ROOT)
        self.output = self.work_root / 'output'
        self.output.mkdir(parents=True, exist_ok=True)
        self.token = secrets.token_urlsafe(32)
        from .native_engine import EditorPreview
        self.editor = EditorPreview(self.work_root)
        self.assets = {}
        self.commands = queue.Queue()
        self.pending = {}
        self.lock = threading.Lock()
        self.state = {'ready': False}
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), self.handler())
        self.server.daemon_threads = True
        self.port = self.server.server_port

    def start(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.endpoint = self.output / 'endpoint.json'
        self.endpoint.write_text(json.dumps({'url':f'http://127.0.0.1:{self.port}', 'token':self.token}), encoding='utf-8')

    def stop(self):
        self.server.shutdown()
        if getattr(self,'endpoint',None) and self.endpoint.exists():
            try:
                if json.loads(self.endpoint.read_text())['token']==self.token: self.endpoint.unlink()
            except (OSError, ValueError): pass

    def output_path(self, filename, suffix=None):
        path = (self.output / filename).resolve()
        if not path.is_relative_to(self.output) or path == self.output: raise ValueError('Outputs must stay inside the project output directory')
        if suffix and path.suffix.lower() != suffix: raise ValueError(f'Output must end in {suffix}')
        return path

    def register(self, path):
        path = Path(path).resolve()
        key = secrets.token_hex(12)
        self.assets[key] = path
        return f'/asset/{key}?token={self.token}'

    def inspect(self, path):
        file = M3File(path)
        report = file.inspect()
        report['modelUrl'] = self.register(file.path)
        resolver = TextureResolver(file.path)
        # Only creations may fall back to the shared reference texture library.
        # Existing external/reference models retain their two-location policy.
        if self.studio.contains(file.path) and self.library.root:
            shared=TextureResolver(self.library.root/'Assets'/'_studio_lookup.m3')
            for root in shared.roots:
                if root.name.casefold()=='textures' and root not in resolver.roots:
                    resolver.roots.append(root)
                    if root.is_dir():
                        for p in sorted(root.iterdir()):
                            if p.is_file() and p.suffix.lower()=='.dds':resolver.files.setdefault(p.name.casefold(),p.resolve())
        report['textureSearchRoots'] = [str(p) for p in resolver.roots]
        report['textureUrls'], report['texturePaths'], report['missingTextures'] = {}, {}, []
        for name in report['textures']:
            found = resolver.resolve(name)
            if found:
                report['textureUrls'][name.lower()] = self.register(found)
                report['texturePaths'][name] = str(found)
            else:
                report['missingTextures'].append(name)
        return report

    def command(self, action, args, timeout=90):
        ident = secrets.token_hex(12)
        event = threading.Event()
        record = {'event':event, 'result':None}
        with self.lock: self.pending[ident] = record
        self.commands.put(dict(id=ident, action=action, args=args))
        try:
            if not event.wait(timeout): raise TimeoutError('Preview did not respond. Start the desktop viewer and wait for it to be ready.')
            result = record['result']
            if result.get('error'): raise RuntimeError(result['error'])
            return result
        finally:
            with self.lock: self.pending.pop(ident, None)

    def dispatch(self, action, args):
        if action == 'get_state': return self.state
        if action == 'get_editor_status': return self.editor.status()
        if action == 'open_editor_preview':
            return self.editor.open(args['path'], args.get('sequence', 0))
        if action in ('render_editor_preview', 'capture_editor_comparison'):
            local = None
            if action == 'capture_editor_comparison':
                session = self.editor.session
                if not session or self.state.get('model') != session['model']:
                    raise ValueError('请先把 Lab 当前模型打开到官方编辑器预览')
                if self.state.get('sequence') != session['sequenceRequested']:
                    raise ValueError('动画已切换，请重新打开官方预览')
                local = self.dispatch('render_preview', {})
            result = self.editor.capture()
            result['imageUrl'] = self.register(result['path'])
            if local:
                result['lab'] = local
                result['labImageUrl'] = self.register(local['path'])
            return result
        if action == 'inspect_model': return self.inspect(args['path'])
        if action == 'get_schema':
            tag, version = args.get('tag','PAR_'), args.get('version',24)
            fields, size = SCHEMA.layout(tag,version)
            return {'tag':tag,'version':version,'size':size,'fields':fields,
                    'semanticEvidence':json.loads((ROOT/'schemas/semantics.json').read_text(encoding='utf-8'))}
        if action in ('edit_particles','edit_materials','create_effect'):
            template = args.get('path') or str(ROOT/'examples/assets/models/storm_fx_fenix_base_laser_cast.m3')
            if not Path(template).is_file():
                raise ValueError('Specify the path to an existing local .m3 template')
            output = self.output_path(args['output'], '.m3')
            edits = args.get('edits')
            if action=='create_effect':
                # A validated binary template supplies bones, materials and references.
                # The AI supplies explicit semantic parameters, not raw offsets.
                parts=M3File(template).entries('PAR_')
                edits=[{'index':i,'fields':{'emissionRate':0.0,'partEmit':0}} for i in range(len(parts))]
                if not parts: raise ValueError('Template has no particle emitters')
                fields=dict(emissionRate=30.0,partEmit=0,lifespan1=1.5,emissionSpeed1=2.0,
                            particleSizes1=[0.08,0.18,0.0],particleType=0,
                            initialColor1=[255,180,60,255],middleColor1=[255,80,20,180],finalColor1=[60,10,0,0],
                            additionalFlags=8,flags=0,emissionAreaType=0,emissionType=0,
                            emissionAngleX=0.0,emissionAngleY=90.0)
                fields.update(args.get('fields',{}))
                emitter=args.get('emitter',0)
                if type(emitter) is not int or not 0 <= emitter < len(parts): raise ValueError(f'Emitter index must be in 0..{len(parts)-1}')
                edits[emitter]['fields'].update(fields)
            return M3File(template).patch_particles(edits,output,args.get("tag","LAYR") if action=="edit_materials" else "PAR_")
        if action == 'render_preview':
            result=self.command(action,args)
            png=result.pop('png',None)
            if not png: raise RuntimeError('Renderer returned no image')
            path=self.output_path(args.get('output',f'preview-{time.time_ns()}.png'),'.png')
            with path.open('xb') as f:f.write(base64.b64decode(png.split(',',1)[1]))
            result['path']=str(path)
            return result
        if action in ('open_model','set_time','set_camera','set_sequence','set_model_position'):
            return self.command(action,args)
        raise ValueError(f'Unknown action {action}')

    def handler(self):
        service=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def send(self,code,data,ctype='application/json'):
                if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode('utf-8')
                self.send_response(code);self.send_header('Content-Type',ctype)
                self.send_header('Content-Length',str(len(data)))
                self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
            def authorized(self,q):
                return secrets.compare_digest(self.headers.get('X-Lab-Token','') or q.get('token',[''])[0],service.token)
            def do_GET(self):
                u=urlparse(self.path);q=parse_qs(u.query)
                try:
                    if u.path.startswith(('/api/','/asset/')):
                        if not self.authorized(q): return self.send(403,{'error':'Session token required'})
                    if u.path=='/api/next':
                        try: result=service.commands.get_nowait()
                        except queue.Empty: result=None
                        return self.send(200,result)
                    if u.path=='/api/library':return self.send(200,service.library.catalog())
                    if u.path=='/api/studio':return self.send(200,service.studio.catalog(service.register))
                    if u.path=='/api/examples':
                        return self.send(200,[str(p) for p in (ROOT/'examples').rglob('*.m3')])
                    if u.path.startswith('/asset/'):
                        p=service.assets[u.path.split('/')[-1]]
                        if p.suffix.lower() in ('.dds','.tga'):
                            from PIL import Image
                            out=io.BytesIO()
                            with Image.open(p) as im: im.convert('RGBA').save(out,format='PNG')
                            return self.send(200,out.getvalue(),'image/png')
                        return self.send(200,p.read_bytes(),mimetypes.guess_type(p)[0] or 'application/octet-stream')
                    p=(ROOT/'web'/('index.html' if u.path=='/' else u.path.lstrip('/'))).resolve()
                    if not p.is_relative_to(ROOT/'web') or not p.is_file():return self.send(404,{'error':'Not found'})
                    return self.send(200,p.read_bytes(),mimetypes.guess_type(p)[0] or 'application/octet-stream')
                except Exception as e:self.send(400,{'error':str(e)})
            def do_POST(self):
                u=urlparse(self.path);q=parse_qs(u.query)
                if not self.authorized(q):return self.send(403,{'error':'Session token required'})
                try:
                    size=int(self.headers.get('Content-Length','0'))
                    if not 0<=size<=32*1024*1024:raise ValueError('Request too large')
                    body=json.loads(self.rfile.read(size))
                    if u.path=='/api/result':
                        with service.lock:record=service.pending.get(body['id'])
                        if record:record['result']=body['result'];record['event'].set()
                        return self.send(200,{'ok':True})
                    if u.path=='/api/state':service.state=body;return self.send(200,{'ok':True})
                    if u.path=='/api/inspect':return self.send(200,service.inspect(body['path']))
                    if u.path=='/api/call':return self.send(200,service.dispatch(body['action'],body.get('args',{})))
                    return self.send(404,{'error':'Not found'})
                except Exception as e:self.send(400,{'error':str(e)})
        return Handler
