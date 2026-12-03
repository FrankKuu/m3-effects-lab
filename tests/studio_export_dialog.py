"""Exercise the production Qt export dialog in an isolated test window."""
import json,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from PySide6.QtCore import QTimer,QUrl,QUrlQuery
from PySide6.QtWidgets import QApplication,QDialog,QLineEdit
from app.service import Service
from app.studio_export import export_with_dialog
app=QApplication([])
with tempfile.TemporaryDirectory(dir=ROOT/'output') as directory:
 service=Service(directory);model=ROOT/'creations/Assets/effects/sakura_fall/sakura_fall.m3'
 dest=Path(directory)/'目标 文件夹/AsSeTs';initial=[];mode='cancel'
 def drive():
  for dialog in app.topLevelWidgets():
   if isinstance(dialog,QDialog) and dialog.isVisible():
    field=dialog.findChild(QLineEdit,'export-directory')
    if field:
     initial.append(field.text())
     if mode=='cancel':dialog.reject()
     else:field.setText(str(dest));dialog.accept()
 timer=QTimer();timer.setInterval(40);timer.timeout.connect(drive);timer.start()
 try:
  assert export_with_dialog(service,model,None)=={'cancelled':True}
  assert Path(initial[0]).name.casefold()=='assets' and not dest.exists()
  mode='accept';result=export_with_dialog(service,model,None)
  assert Path(result['model']).is_file() and len(result['copiedTextures'])==1
  mode='cancel';assert export_with_dialog(service,model,None)=={'cancelled':True}
  assert Path(initial[-1])==dest
  query=QUrlQuery();query.addQueryItem('path',str(dest/'樱花.m3'));url=QUrl('lab://export-studio');url.setQuery(query)
  assert QUrlQuery(url).queryItemValue('path',QUrl.ComponentFormattingOption.FullyDecoded)==str(dest/'樱花.m3')
  print(json.dumps(dict(passed=True,cancelPreserved=True,rememberedDirectory=True,exportedDDS=len(result['copiedTextures']))))
 finally:timer.stop();service.server.server_close()
