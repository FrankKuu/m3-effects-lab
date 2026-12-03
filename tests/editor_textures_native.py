"""Trusted click -> real native directory dialog -> DDS -> mocked editor IPC."""
import json, os, sys, tempfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-logging --no-first-run --enable-webgl'
from PySide6.QtCore import QTimer, Qt, QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QLineEdit, QMainWindow
from PySide6.QtWebEngineWidgets import QWebEngineView
import launcher
from app.native_engine import EditorPreview
mode=sys.argv[1] if len(sys.argv)>1 else 'success'
app=QApplication([])
class HiddenWindow(QMainWindow):
 def __init__(self):super().__init__();self.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen,True)
with tempfile.TemporaryDirectory(dir=ROOT/'output') as temp:
 launcher.BASE=Path(temp);dest=Path(temp)/'测试模组/Assets/TeXtUrEs'
 if mode!='invalid':dest.mkdir(parents=True)
 phase=0;pending=False;passed=False;last_status='';opened=[];dialogs=[]
 def fake_open(self,path,sequence=0):
  # This is reached through the real HTTP handler, after native preparation.
  assert (dest/'Sakura_Petals_3x3.dds').read_bytes()==(ROOT/'creations/Assets/Textures/Sakura_Petals_3x3.dds').read_bytes()
  opened.append((path,sequence));return {'loadCommandConsumed':True}
 def drive():
  global phase,pending,passed
  for widget in app.topLevelWidgets():
   if isinstance(widget,QDialog) and widget.isVisible():
    field=widget.findChild(QLineEdit,'editor-texture-directory')
    if field:
     dialogs.append(field.text())
     if mode=='cancel':widget.reject()
     else:field.setText(str(dest));widget.accept()
     return
  if pending:return
  view=next((w.findChild(QWebEngineView) for w in app.topLevelWidgets() if isinstance(w,QMainWindow)),None)
  if not view:return
  code=["!!window.lab&&document.querySelectorAll('.studio-card').length>=1",
        "!!window.lab?.studio.state().selected&&!window.lab.studio.state().loading",
        "JSON.stringify({status:document.getElementById('status').textContent,disabled:document.getElementById('editor-open').disabled})"][min(phase,2)]
  pending=True
  def reply(value):
   global phase,pending,passed,last_status
   pending=False
   if not value:return
   if phase==0:
    phase=1;view.page().runJavaScript("document.getElementById('tab-controls').click();document.querySelector('.studio-card').click()")
   elif phase==1:
    phase=2
    def click(value):
     rect=json.loads(value)
     QTest.mouseClick(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(round(rect[0]),round(rect[1])))
    view.page().runJavaScript("(()=>{const e=document.getElementById('editor-open');e.scrollIntoView({block:'nearest'});const r=e.getBoundingClientRect();return JSON.stringify([r.x+r.width/2,r.y+r.height/2]);})()",click)
   else:
    data=json.loads(value);last_status=data['status']
    if data['disabled'] or not dialogs:return
    if mode=='success':passed=len(opened)==1 and '已同步 1 个 DDS' in last_status
    elif mode=='cancel':passed=not opened and '已取消官方预览' in last_status
    else:passed=not opened and '未打开官方预览' in last_status
    if not passed:return
    timer.stop();app.exit(0)
  view.page().runJavaScript(code,reply)
 timer=QTimer();timer.timeout.connect(drive);timer.start(100)
 deadline=QTimer();deadline.setSingleShot(True);deadline.timeout.connect(lambda:app.exit(2));deadline.start(25000)
 with patch('PySide6.QtWidgets.QApplication',return_value=app),patch('PySide6.QtWidgets.QMainWindow',HiddenWindow),patch.object(sys,'argv',['launcher.py']),patch('app.editor_textures.DEFAULT_DIRECTORY',Path(temp)/'missing'),patch.object(EditorPreview,'open',fake_open):
  code=launcher.main()
 deadline.stop();timer.stop()
 assert code==0 and passed,(code,phase,last_status,dialogs,opened)
 result=dict(passed=True,mode=mode,buttonNavigation=True,nativeDialog=True,editorCalls=len(opened))
 (ROOT/('output/editor-texture-native-'+mode+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
