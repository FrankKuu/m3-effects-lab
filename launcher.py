"""Desktop viewer; user-selected studio exports can target another directory."""
import argparse
import json
import os
import sys
from pathlib import Path

BASE=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-logging --no-first-run --enable-webgl'
sys.dont_write_bytecode=True


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model',nargs='?')
    parser.add_argument('--mcp',action='store_true')
    parser.add_argument('--render',metavar='PNG')
    parser.add_argument('--ui-screenshot')
    parser.add_argument('--diagnostics',action='store_true')
    parser.add_argument('--ground',action='store_true',help='Show preview ground and supported M3 ground projections')
    parser.add_argument('--time',type=float,default=0.5)
    parser.add_argument('--sequence',type=int,default=0)
    parser.add_argument('--seed',type=int,default=12345)
    parser.add_argument('--width',type=int,default=1100)
    parser.add_argument('--height',type=int,default=780)
    args=parser.parse_args()
    if args.mcp:
        sys.stdin.reconfigure(encoding='utf-8')
        sys.stdout.reconfigure(encoding='utf-8')
        from app.mcp_server import serve
        return serve(BASE)
    from PySide6.QtCore import QUrl,QUrlQuery,QTimer,Qt
    from PySide6.QtWidgets import QApplication,QMainWindow,QFileDialog
    from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineProfile,QWebEngineSettings
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from app.service import Service
    app=QApplication(sys.argv[:1]);app.setApplicationName('M3 Effects Lab')
    service=Service(BASE);service.start()
    profile=QWebEngineProfile(app) # off-the-record, no browser cache on disk
    profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
    class Page(QWebEnginePage):
        def open_local_model(self, path):
            payload = json.dumps({'path': str(path)}, ensure_ascii=True)
            self.runJavaScript(
                f"window.lab.command('open_model', {payload})"
                ".catch(error => document.getElementById('status').textContent = error.message)"
            )

        def acceptNavigationRequest(self,url,nav_type,is_main):
            if url.scheme()=='lab' and url.host()=='prepare-editor':
                if not is_main or self.url().host()!='127.0.0.1' or self.url().port()!=service.port:return False
                query=QUrlQuery(url)
                model=query.queryItemValue('path',QUrl.ComponentFormattingOption.FullyDecoded)
                request=query.queryItemValue('request')
                def prepare_editor():
                    from app.editor_textures import prepare_with_dialog
                    try:result=prepare_with_dialog(service,model,window)
                    except Exception as e:result={'error':str(e)}
                    self.runJavaScript('window.lab.editor.prepared('+json.dumps(request)+','+json.dumps(result,ensure_ascii=True)+')')
                QTimer.singleShot(0,prepare_editor)
                return False
            if url.scheme()=='lab' and url.host()=='export-studio':
                if not is_main or self.url().host()!='127.0.0.1' or self.url().port()!=service.port:return False
                model=QUrlQuery(url).queryItemValue('path',QUrl.ComponentFormattingOption.FullyDecoded)
                def export():
                    from app.studio_export import export_with_dialog
                    try:result=export_with_dialog(service,model,window)
                    except Exception as e:result={'error':str(e)}
                    self.runJavaScript('window.lab.studio.exportFinished('+json.dumps(result,ensure_ascii=True)+')')
                QTimer.singleShot(0,export)
                return False
            if url.scheme()=='lab' and url.host()=='open':
                selected,_=QFileDialog.getOpenFileName(window,'打开 M3 模型',str(BASE),'M3 models (*.m3)')
                if selected:
                    self.open_local_model(selected)
                return False
            return url.scheme() in ('http','about') and (url.scheme()=='about' or (url.host()=='127.0.0.1' and url.port()==service.port))
        def javaScriptConsoleMessage(self,level,message,line,source):
            if 'Error' in str(level):print(f'JS {source}:{line} {message}',file=sys.stderr,flush=True)

    class ModelView(QWebEngineView):
        @staticmethod
        def dropped_model(event):
            urls = event.mimeData().urls()
            if len(urls) != 1 or not urls[0].isLocalFile():
                return None
            path = Path(urls[0].toLocalFile())
            return path if path.suffix.lower() == '.m3' else None

        def dragEnterEvent(self, event):
            self.dragMoveEvent(event)

        def dragMoveEvent(self, event):
            if self.dropped_model(event) and event.possibleActions() & Qt.DropAction.CopyAction:
                event.setDropAction(Qt.DropAction.CopyAction)
                event.accept()
            else:
                event.ignore()

        def dropEvent(self, event):
            path = self.dropped_model(event)
            if not path or not path.is_file() or not event.possibleActions() & Qt.DropAction.CopyAction:
                event.ignore()
                return
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
            self.page().open_local_model(path)

    view=ModelView();page=Page(profile,view);view.setPage(page)
    view.setAcceptDrops(False)
    view.loadFinished.connect(view.setAcceptDrops)
    page.settings().setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled,True)
    page.settings().setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows,False)
    window=QMainWindow();window.setWindowTitle('M3 Effects Lab · 粒子工作台')
    window.setCentralWidget(view);window.resize(args.width,args.height)
    if args.render:window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen,True)
    window.show()
    view.load(QUrl(f'http://127.0.0.1:{service.port}/?token={service.token}'))
    finished=[False];result_box={}
    def work():
        import threading,time
        def run():
            try:
                for _ in range(240):
                    if service.state.get('ready'):break
                    time.sleep(.25)
                else:raise RuntimeError('Renderer startup timed out')
                if args.model:
                    service.dispatch('open_model',{'path':str(Path(args.model).resolve()),'sequence':args.sequence,'seed':args.seed})
                if args.ground and not args.render:
                    service.dispatch('render_preview',{'time':args.time,'ground':True})
                if args.render:
                    result_box.update(service.dispatch('render_preview',{'time':args.time,'output':args.render,'seed':args.seed,'sequence':args.sequence,'ground':args.ground}))
            except Exception as e:result_box['error']=str(e)
            finally:finished[0]=True
        threading.Thread(target=run,daemon=True).start()
    QTimer.singleShot(0,work)
    timer=QTimer();timer.setInterval(100)
    def check():
        if args.render and finished[0]:
            if args.ui_screenshot:
                shot=service.output_path(args.ui_screenshot,'.png')
                if not shot.exists():view.grab().save(str(shot));result_box['uiScreenshot']=str(shot)
            timer.stop()
            def finish(diagnostic=None):
                if diagnostic:result_box['diagnostics']=json.loads(diagnostic)
                print(json.dumps(result_box,ensure_ascii=False),flush=True)
                app.exit(1 if result_box.get('error') else 0)
            if args.diagnostics:page.runJavaScript('JSON.stringify(window.lab.diagnostics())',finish)
            else:finish()
    timer.timeout.connect(check);timer.start()
    code=app.exec();service.stop();page.deleteLater();view.deleteLater()
    return code

if __name__=='__main__':sys.exit(main() or 0)
