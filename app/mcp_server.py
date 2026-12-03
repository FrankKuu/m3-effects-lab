"""MCP stdio transport (newline-delimited JSON-RPC, protocol 2024-11-05).

No console messages on stdout except protocol messages. Render tools return real
PNG image content and structured diagnostics, not just a screenshot filename.
"""
from __future__ import annotations
import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def obj(properties,required=()):return {'type':'object','properties':properties,'required':list(required),'additionalProperties':False}
STR={'type':'string'}
TOOLS=[
    ('get_editor_status','检查官方 SC2 编辑器预览通道与当前对照会话。',obj({})),
    ('open_editor_preview','在官方编辑器预览中加载 M3 和动画（会替换当前预览场景）。仅启动编辑器，保留窗口供用户观察。',obj({'path':STR,'sequence':{'type':'integer','minimum':0}},['path'])),
    ('render_editor_preview','通过 Art Tools 通道取得编辑器当前预览的真实图像与相机文件。先调用 open_editor_preview；图像并不证明 Lab 渲染一致。',obj({})),
    ('capture_editor_comparison','返回 Lab 与官方编辑器的两张实际图像。须先在两边打开同一模型和动画；时间、相机、灯光、种子尚未同步。',obj({})),
    ('edit_materials','另存修改材质 MAT_ 或纹理层 LAYR 的明确参数。颜色输入 RGBA；拒绝原地覆盖。',obj({'path':STR,'output':STR,'tag':{'type':'string','enum':['MAT_','LAYR']},'edits':{'type':'array','items':obj({'index':{'type':'integer'},'fields':{'type':'object'}},['index','fields'])}},['path','output','edits'])),
    ('get_schema','读取按版本划分的 M3 字段布局、语义证据及已知限制。',obj({'tag':STR,'version':{'type':'integer'}})),
    ('inspect_model','读取实际 M3 中的粒子、条带、材质、动画和纹理缺失信息。',obj({'path':STR},['path'])),
    ('open_model','在桌面预览器打开 M3。首次调用需要时自动启动预览器。',obj({'path':STR,'sequence':{'type':'integer'},'seed':{'type':'integer'}},['path'])),
    ('get_state','获取预览器当前模型、时间、相机、粒子数及兼容性状态。',obj({})),
    ('set_time','以固定种子从头模拟到指定秒数，可重复截图。',obj({'time':{'type':'number','minimum':0,'maximum':60},'seed':{'type':'integer'}},['time'])),
    ('set_sequence','切换动画序列并重置模拟。',obj({'sequence':{'type':'integer','minimum':0}},['sequence'])),
    ('set_model_position','设置模型位置偏移，不清除现有拖尾；height 为 Z 高度。',obj({'x':{'type':'number'},'y':{'type':'number'},'height':{'type':'number'}})),
    ('set_camera','设置轨道相机，角度为弧度，target 为模型坐标。',obj({'yaw':{'type':'number'},'pitch':{'type':'number'},'distance':{'type':'number','exclusiveMinimum':0},'target':{'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3}})),
    ('render_preview','返回实际渲染 PNG 图像及状态。注意检查 warnings 和 officialParityVerified；图片不是官方 SC2 验收结果。',obj({'path':STR,'time':{'type':'number','minimum':0,'maximum':60},'seed':{'type':'integer'},'sequence':{'type':'integer'},'output':STR,'camera':{'type':'object'},'ground':{'type':'boolean'},'preserveSimulation':{'type':'boolean','description':'为 true 时抓取当前现场，保留鼠标移动拖尾；不能同时指定 path/sequence/time/seed。'}})),
    ('edit_particles','把粒子字段写入新的 M3。动画字段会明确改为静态覆盖；保持其余二进制字节不变。输出仅限 output 下的新文件。向量按 XYZ、颜色按 RGBA。',obj({'path':STR,'output':STR,'edits':{'type':'array','items':obj({'index':{'type':'integer'},'fields':{'type':'object'}},['index','fields'])}},['path','output','edits'])),
    ('create_effect','基于已有 M3 模板创建新粒子效果，保留模板的骨骼、材质和贴图引用。可省略 path 使用附带模板。字段是语义参数而不是二进制偏移；颜色 RGBA 0–255。',obj({'path':STR,'output':STR,'emitter':{'type':'integer','minimum':0},'fields':{'type':'object'}},['output'])),
]


def serve(base):
    base=Path(base)
    endpoint=base/'output/endpoint.json'
    direct=None
    def request(action,args):
        nonlocal direct
        if action in ('inspect_model','get_schema','edit_particles','edit_materials','create_effect'):
            from .service import Service
            if direct is None:direct=Service(base)
            return direct.dispatch(action,args)
        def call():
            settings=json.loads(endpoint.read_text(encoding='utf-8'))
            req=urllib.request.Request(settings['url']+'/api/call',data=json.dumps({'action':action,'args':args}).encode(),headers={'Content-Type':'application/json','X-Lab-Token':settings['token']})
            try:
                with urllib.request.urlopen(req,timeout=100) as response:return json.load(response)
            except urllib.error.HTTPError as e:raise RuntimeError(json.load(e).get('error',str(e)))
        try:return call()
        except (FileNotFoundError,urllib.error.URLError,ConnectionError):
            if getattr(sys,'frozen',False):command=[sys.executable]
            else:command=[sys.executable,'-B',str(base/'launcher.py')]
            subprocess.Popen(command,cwd=base,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for _ in range(120):
                time.sleep(.25)
                try:return call()
                except (FileNotFoundError,urllib.error.URLError,ConnectionError):pass
            raise RuntimeError('Desktop viewer could not start')
    try:
        for line in sys.stdin:
            try:
                message=json.loads(line);ident=message.get('id');method=message.get('method');params=message.get('params',{})
                if ident is None:continue
                if method=='initialize':result={'protocolVersion':'2024-11-05','capabilities':{'tools':{'listChanged':False}},'serverInfo':{'name':'m3-effects-lab','version':'0.1.0'},'instructions':'生成后必须重新加载实际 M3 并调用 render_preview 检查图像。未验证功能不得宣称与 SC2 一致。'}
                elif method=='ping':result={}
                elif method=='tools/list':result={'tools':[{'name':n,'description':d,'inputSchema':s} for n,d,s in TOOLS]}
                elif method=='tools/call':
                    try:
                        name=params['name']
                        if name not in {t[0] for t in TOOLS}:raise ValueError('Unknown tool')
                        value=request(name,params.get('arguments',{}))
                        content=[{'type':'text','text':json.dumps(value,ensure_ascii=False)}]
                        if name in ('render_preview','render_editor_preview','capture_editor_comparison'):content.append({'type':'image','mimeType':'image/png','data':base64.b64encode(Path(value['path']).read_bytes()).decode()})
                        if name=='capture_editor_comparison':content.append({'type':'image','mimeType':'image/png','data':base64.b64encode(Path(value['lab']['path']).read_bytes()).decode()})
                        result={'content':content,'isError':False}
                    except Exception as e:result={'content':[{'type':'text','text':str(e)}],'isError':True}
                else:
                    print(json.dumps({'jsonrpc':'2.0','id':ident,'error':{'code':-32601,'message':'Method not found'}}),flush=True);continue
                print(json.dumps({'jsonrpc':'2.0','id':ident,'result':result},ensure_ascii=False),flush=True)
            except Exception as e:
                print(json.dumps({'jsonrpc':'2.0','id':None,'error':{'code':-32700,'message':str(e)}}),flush=True)
    finally:
        if direct is not None:direct.server.server_close()
