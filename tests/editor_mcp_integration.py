"""Opt-in live test: EXE + MCP + actual SC2 editor. Leaves preview windows open."""
import base64,io,json,subprocess,sys,time,urllib.request
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]

def main():
    exe=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'dist/M3EffectsLab/M3EffectsLab.exe'
    model=ROOT/'reference-library/Assets/ui/feedback/aibeaconassault/aibeaconassault.m3'
    # Launch the updated build explicitly; never accidentally test an old viewer.
    endpoint=exe.parent/'output/endpoint.json'
    previous=endpoint.read_bytes() if endpoint.exists() else b''
    subprocess.Popen([str(exe),str(model),'--sequence','1'],cwd=exe.parent,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(240):
        if endpoint.exists() and endpoint.read_bytes()!=previous:
            try:
                config=json.loads(endpoint.read_text());req=urllib.request.Request(config['url']+'/api/call',data=b'{"action":"get_state","args":{}}',headers={'Content-Type':'application/json','X-Lab-Token':config['token']})
                with urllib.request.urlopen(req,timeout=2) as response:state=json.load(response)
                if state.get('model')==str(model) and state.get('sequence')==1:break
            except (OSError,ValueError):pass
        time.sleep(.25)
    else:raise RuntimeError('Updated EXE startup failed')
    proc=subprocess.Popen([str(exe),'--mcp'],cwd=exe.parent,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
    counter=0
    def rpc(method,params):
        nonlocal counter
        counter+=1;proc.stdin.write(json.dumps({'jsonrpc':'2.0','id':counter,'method':method,'params':params})+'\n');proc.stdin.flush()
        result=json.loads(proc.stdout.readline())['result']
        if result.get('isError'):raise RuntimeError(result['content'])
        return result
    def call(name,args={}):return rpc('tools/call',{'name':name,'arguments':args})
    try:
        rpc('initialize',{})
        names={t['name'] for t in rpc('tools/list',{})['tools']}
        assert {'open_editor_preview','render_editor_preview','capture_editor_comparison'} <= names
        call('open_editor_preview',{'path':str(model),'sequence':1})
        time.sleep(2)
        call('set_camera',{'yaw':-1.57079632679,'pitch':0.977384381,'distance':15.861242,'target':[0,0,0]})
        result=call('capture_editor_comparison')
        metadata=json.loads(result['content'][0]['text'])
        assert metadata['officialFrameCaptured'] and not metadata['officialParityVerified']
        images=[c for c in result['content'] if c['type']=='image'];assert len(images)==2
        decoded=[]
        for item in images:
            im=Image.open(io.BytesIO(base64.b64decode(item['data']))).convert('RGB');im.load()
            assert len(im.getcolors(im.width*im.height))>20,'Blank image'
            decoded.append(im)
        # Independent timestamps and cameras are recorded, not claimed aligned.
        sheet=Image.new('RGB',(1400,650),(18,23,28));d=ImageDraw.Draw(sheet)
        for index,(label,im) in enumerate(zip(['Lab / reconstructed renderer','Official SC2 editor / native renderer'],reversed(decoded))):
            im.thumbnail((690,590));sheet.paste(im,(index*700+(700-im.width)//2,40+(590-im.height)//2));d.text((index*700+15,15),label,fill='white')
        dest=ROOT/'output/editor-comparison-verified.jpg';sheet.save(dest,quality=92)
        (ROOT/'output/editor-exe-validation.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'passed':True,'toolCount':len(names),'comparison':str(dest),'native':metadata['path'],'lab':metadata['lab']['path']},ensure_ascii=False))
    finally:
        proc.stdin.close();proc.wait(timeout=10)
if __name__=='__main__':main()
