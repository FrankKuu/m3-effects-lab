"""End-to-end stdio MCP test: write M3, reload it, obtain real image content."""
import base64
import hashlib
import io
import json
import subprocess
import shutil
import sys
import time
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]

def main():
    executable=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
    command=[str(executable),'--mcp'] if executable else [sys.executable,'-B',str(ROOT/'launcher.py'),'--mcp']
    proc=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    counter=0
    def rpc(method,params=None):
        nonlocal counter
        counter+=1
        proc.stdin.write(json.dumps({'jsonrpc':'2.0','id':counter,'method':method,'params':params or {}},ensure_ascii=True)+'\n');proc.stdin.flush()
        line=proc.stdout.readline()
        if not line:raise RuntimeError(proc.stderr.read())
        response=json.loads(line)
        if 'error'in response:raise RuntimeError(response['error'])
        return response['result']
    def call(name,arguments):
        result=rpc('tools/call',{'name':name,'arguments':arguments})
        if result.get('isError'):raise RuntimeError(result['content'])
        return result,json.loads(result['content'][0]['text'])
    stamp=str(time.time_ns())
    try:
        init=rpc('initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'lab-integration-test','version':'1'}})
        proc.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n');proc.stdin.flush()
        tools=rpc('tools/list')['tools'];assert len(tools)==15
        _,schema=call('get_schema',{'tag':'PAR_','version':24});assert schema['size']==1496
        assets=executable.parent/'_internal/examples' if executable else ROOT/'examples'
        template=str(assets/'assets/models/storm_fx_fenix_base_laser_cast.m3')
        _,created=call('create_effect',{'path':template,'output':f'fixture-{stamp}/ai-sparks.m3','fields':{'emissionRate':36.0,'lifespan1':1.5,'emissionSpeed1':1.2,'emissionSpreadX':0.2,'emissionSpreadY':0.3,'particleSizes1':[0.04,0.08,0.0],'zAcceleration':-0.5}})
        _,inspection=call('inspect_model',{'path':created['path']})
        assert inspection['particles'][0]['emissionRate']['initValue']==36
        # Generated models live outside Assets: copy their texture fixtures alongside.
        for texture in inspection['textures']:
            name=texture.replace('\\','/').split('/')[-1]
            shutil.copy2(assets/'assets/textures'/name,Path(created['path']).parent/name)
        # Neutralize constant material tint so emitter RGBA controls color.
        edits=[{'index':i,'fields':{'color':[255,255,255,255]}} for i,l in enumerate(inspection['layers']) if l['flags']&1024]
        _,tinted=call('edit_materials',{'path':created['path'],'output':f'fixture-{stamp}/ai-sparks-neutral.m3','tag':'LAYR','edits':edits})
        _,opened=call('open_model',{'path':tinted['path'],'seed':765,'sequence':0})
        assert opened['ready'] and not opened['missingTextures']
        # Frame the entire sampled trajectory. A late-frame center and hardcoded 2.4
        # distance can exclude early particles when the authored emission axis changes.
        bounds=[]
        for seconds in (.25,.75,1.25):
            _,framed=call('set_time',{'time':seconds,'seed':765})
            bounds.append(framed['particleBounds'])
        lo=[min(b['min'][k] for b in bounds) for k in range(3)]
        hi=[max(b['max'][k] for b in bounds) for k in range(3)]
        camera={'yaw':0.8,'pitch':0.4,'distance':max(2.4,sum((a-b)**2 for a,b in zip(hi,lo))**.5*2.2),'target':[(a+b)/2 for a,b in zip(lo,hi)]}
        call('set_camera',camera)
        records=[];hashes=[]
        for n,t in enumerate([.25,.75,1.25,1.25]):
            result,metadata=call('render_preview',{'time':t,'seed':765,'output':f'mcp-{stamp}-{n}.png'})
            payload=result['content'][1];assert payload['type']=='image' and payload['mimeType']=='image/png'
            raw=base64.b64decode(payload['data']);im=Image.open(io.BytesIO(raw)).convert('RGB')
            colors=im.getcolors(im.width*im.height);assert colors and len(colors)>10,'Blank or nearly blank frame'
            assert metadata['liveParticles']>0 and metadata['officialParityVerified'] is False
            assert Path(metadata['path']).read_bytes()==raw
            hashes.append(hashlib.sha256(raw).hexdigest());records.append(metadata)
        assert hashes[-1]==hashes[-2],'Same file/time/seed/camera did not reproduce exactly'
        report={'camera':camera,'sampledBounds':bounds,'protocol':init['protocolVersion'],'toolCount':len(tools),'created':tinted,'frames':records,'imageHashes':hashes,'deterministicReplay':True,'officialParityVerified':False}
        output=ROOT/'output'/('mcp-exe-validation.json' if executable else 'mcp-source-validation.json')
        output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'passed':True,'report':str(output),'frames':len(records),'createdModel':tinted['path']},ensure_ascii=False))
    finally:
        proc.stdin.close()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=5)

if __name__=='__main__':main()
