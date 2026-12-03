import time,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.native_engine import EditorPreview
editor=EditorPreview(Path.cwd())
result=editor.open('reference-library/Assets/ui/feedback/aibeaconassault/aibeaconassault.m3',1)
time.sleep(2)
image=editor.capture()
print(json.dumps({'session':result['id'],'path':image['path'],'size':[image['width'],image['height']],'officialFrameCaptured':image['officialFrameCaptured']},ensure_ascii=False))
