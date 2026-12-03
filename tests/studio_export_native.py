"""Click the real page button through launcher navigation and the Qt dialog."""
import json,os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-logging --no-first-run --enable-webgl'
from PySide6.QtCore import QTimer,Qt,QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication,QDialog,QLineEdit,QMainWindow
from PySide6.QtWebEngineWidgets import QWebEngineView
import launcher
app=QApplication([])
class HiddenWindow(QMainWindow):
 def __init__(self):super().__init__();self.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen,True)
with tempfile.TemporaryDirectory(dir=ROOT/'output') as temp:
 launcher.BASE=Path(temp);dest=Path(temp)/'导出目录/AsSeTs';phase=0;pending=False;passed=False;last_status='' 
 def drive():
  global phase,pending,passed
  for widget in app.topLevelWidgets():
   if isinstance(widget,QDialog) and widget.isVisible():
    field=widget.findChild(QLineEdit,'export-directory')
    if field:field.setText(str(dest));widget.accept();return
  if pending:return
  view=next((w.findChild(QWebEngineView) for w in app.topLevelWidgets() if isinstance(w,QMainWindow)),None)
  if not view:return
  code=["!!window.lab&&document.querySelectorAll('.studio-card').length>=1",
        "!!window.lab?.studio.state().selected&&!window.lab.studio.state().loading",
        "document.getElementById('studio-message')?.textContent"][min(phase,2)]
  pending=True
  def reply(ready):
   global phase,pending,passed,last_status
   pending=False
   if phase==2:
    last_status=str(ready)
    if not last_status.startswith('已导出至 '):return
   if not ready:return
   if phase==0:
    phase=1;view.page().runJavaScript("document.getElementById('tab-controls').click();document.querySelector('.studio-card').click()")
   elif phase==1:
    phase=2
    def click(value):
     rect=json.loads(value)
     QTest.mouseClick(view.focusProxy(),Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(round(rect[0]),round(rect[1])))
    view.page().runJavaScript("(()=>{const e=document.getElementById('studio-export');e.scrollIntoView({block:'nearest'});const r=e.getBoundingClientRect();return JSON.stringify([r.x+r.width/2,r.y+r.height/2]);})()",click)
   else:
    passed=(dest/'models/sakura_fall.m3').is_file() and (dest/'textures/Sakura_Petals_3x3.dds').is_file()
    timer.stop();app.exit(0 if passed else 1)
  view.page().runJavaScript(code,reply)
 timer=QTimer();timer.timeout.connect(drive);timer.start(100)
 deadline=QTimer();deadline.setSingleShot(True);deadline.timeout.connect(lambda:app.exit(2));deadline.start(20000)
 with patch('PySide6.QtWidgets.QApplication',return_value=app),patch('PySide6.QtWidgets.QMainWindow',HiddenWindow),patch.object(sys,'argv',['launcher.py']):
  code=launcher.main()
 deadline.stop();timer.stop()
 assert code==0 and passed,(code,phase,last_status)
 result=dict(passed=True,buttonNavigation=True,nativeDialog=True,modelAndDDS=True)
 (ROOT/'output/studio-export-native-validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
