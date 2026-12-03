"""Exercise actual library controls in Qt WebEngine, including real model loads."""
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['QTWEBENGINE_CHROMIUM_FLAGS'] = '--disable-logging --no-first-run --enable-webgl'
from PySide6.QtCore import QUrl, Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from app.service import Service

app = QApplication([])
service = Service(ROOT)
service.start()
view = QWebEngineView()
profile = QWebEngineProfile(app)
page = QWebEnginePage(profile, view)
view.setPage(page)
view.resize(1200, 820)
view.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
view.show()
view.load(QUrl(f'http://127.0.0.1:{service.port}/?token={service.token}'))


def js(code):
    output = []
    page.runJavaScript(code, output.append)
    end = time.monotonic() + 10
    while not output and time.monotonic() < end:
        app.processEvents()
        time.sleep(.01)
    assert output, 'JavaScript response timed out'
    return output[0]


def wait(condition):
    end = time.monotonic() + 60
    while time.monotonic() < end:
        if js(condition):
            return
        app.processEvents()
        time.sleep(.05)
    raise AssertionError(js("document.getElementById('library-message').textContent"))


def search(text):
    js("document.getElementById('library-search').value=" + json.dumps(text) + ";document.getElementById('library-search').dispatchEvent(new Event('input'))")


try:
    expected_count=len(service.library.catalog()['items'])
    wait('!!window.lab && window.lab.library.state().total==='+str(expected_count))
    search('金黄')
    assert js("document.querySelectorAll('.library-item').length") > 5
    search('airunits_teleport')
    assert js("document.querySelectorAll('.library-item').length") == 2
    js("document.getElementById('library-autoplay').checked=false;document.querySelector('.library-item').click()")
    wait("!!window.lab.library.state().selected && !window.lab.library.state().loading")
    first = json.loads(js('JSON.stringify(window.lab.state())'))
    assert 'teleportin' in first['model'].lower()
    js("document.getElementById('library-next').click()")
    wait("window.lab.library.state().selected.toLowerCase().includes('teleportout') && !window.lab.library.state().loading")
    second = json.loads(js('JSON.stringify(window.lab.state())'))
    assert second['model'] != first['model']
    assert not first['missingTextures'] and not second['missingTextures']
    # Both reference models now have complete DDS dependencies.
    assert len(service.inspect(first['model'])['textureUrls']) > 0
    js("document.getElementById('tab-controls').click()")
    assert js("!document.getElementById('studio-pane').hidden")
    assert js("document.getElementById('tab-controls').textContent")=='创作台'
    js("document.getElementById('tab-library').click()")
    search('绿色')
    view.grab().save(str(ROOT / 'output/library-ui.png'))
    result = {'passed': True, 'libraryModels': expected_count, 'first': first, 'second': second,
              'screenshot': str(ROOT / 'output/library-ui.png')}
    (ROOT / 'output/library-ui-validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'passed': True, 'first': Path(first['model']).name, 'second': Path(second['model']).name}, ensure_ascii=False))
finally:
    view.close()
    service.stop()
