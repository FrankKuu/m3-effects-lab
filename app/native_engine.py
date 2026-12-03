"""Official SC2 editor preview through the Art Tools shared-memory protocol.

Uses only editor CLI and its existing local IPC, never the game client or UI
input. See docs/EDITOR_REFERENCE.md for protocol evidence and limitations.
"""
from __future__ import annotations
import ctypes
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import threading
import time
import xml.etree.ElementTree as ET
from .m3file import M3File
from .textures import TextureResolver

MAPPING = 'StarCraft II Editor File'
_LOCK = threading.Lock()

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def packet(command, path):
    if command not in (2, 6, 7):
        raise ValueError('Unsupported editor command')
    text = str(path)
    if '\0' in text:
        raise ValueError('NUL in path')
    raw = text.encode('utf-8')
    # Official fixed-capacity path strings serialize as NUL-terminated UTF-8.
    if len(raw) >= 260:
        raise ValueError('编辑器预览路径必须少于 260 个 UTF-8 字节')
    data = b'3' + struct.pack('<I', command) + raw + b'\0\0' + struct.pack('<I', 0)
    if len(data) > 512:
        raise ValueError('Editor packet exceeds shared memory')
    return data

class Channel:
    def __init__(self):
        if os.name != 'nt':
            raise RuntimeError('官方编辑器预览仅支持 Windows')
        self.k = k = ctypes.WinDLL('kernel32', use_last_error=True)
        signatures = {
            'OpenFileMappingW': ([ctypes.c_uint, ctypes.c_int, ctypes.c_wchar_p], ctypes.c_void_p),
            'MapViewOfFile': ([ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint, ctypes.c_size_t], ctypes.c_void_p),
            'UnmapViewOfFile': ([ctypes.c_void_p], ctypes.c_int),
            'CloseHandle': ([ctypes.c_void_p], ctypes.c_int),
            'CreateMutexW': ([ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p], ctypes.c_void_p),
            'WaitForSingleObject': ([ctypes.c_void_p, ctypes.c_uint], ctypes.c_uint),
            'ReleaseMutex': ([ctypes.c_void_p], ctypes.c_int),
        }
        for name, (args, result) in signatures.items():
            fn = getattr(k, name); fn.argtypes = args; fn.restype = result

    def available(self):
        handle = self.k.OpenFileMappingW(4, False, MAPPING)
        if handle: self.k.CloseHandle(handle)
        return bool(handle)

    def send(self, command, path, timeout=15):
        data = packet(command, path)
        mutex = self.k.CreateMutexW(None, False, 'Local\\M3EffectsLab.EditorPreview')
        if not mutex: raise ctypes.WinError(ctypes.get_last_error())
        acquired = False; handle = address = None
        try:
            result = self.k.WaitForSingleObject(mutex, int(timeout * 1000))
            if result not in (0, 0x80): raise TimeoutError('另一条官方预览请求尚未完成')
            acquired = True
            handle = self.k.OpenFileMappingW(6, False, MAPPING)
            if not handle: raise RuntimeError('未连接官方编辑器，请先打开官方预览')
            address = self.k.MapViewOfFile(handle, 6, 0, 0, 512)
            if not address: raise ctypes.WinError(ctypes.get_last_error())
            deadline = time.monotonic() + timeout
            while ctypes.string_at(address, 1) != b'\0':
                if time.monotonic() > deadline: raise TimeoutError('编辑器通信通道忙碌')
                time.sleep(.05)
            # Publish marker last, so the editor never sees a half-written command.
            ctypes.memmove(address + 1, data[1:], len(data) - 1)
            ctypes.memmove(address, data[:1], 1)
            while ctypes.string_at(address, 1) != b'\0':
                if time.monotonic() > deadline: raise TimeoutError('编辑器未消费预览命令')
                time.sleep(.05)
        finally:
            if address: self.k.UnmapViewOfFile(address)
            if handle: self.k.CloseHandle(handle)
            if acquired: self.k.ReleaseMutex(mutex)
            self.k.CloseHandle(mutex)

def cutscene(path, model, sequence):
    root = ET.Element('CutsceneState', cutsceneVersion='1.200000')
    actor = ET.SubElement(root, 'CCutsceneNodeActor', guid='1', name=model.stem,
                          modelPath=str(model), fromArchive='0', position='0,0,0')
    ET.SubElement(actor, 'CCutsceneElementObject', guid='2', duration='60000', lockedToEnd='1')
    if sequence:
        layer = ET.SubElement(actor, 'CCutsceneNodeAnimLayer', guid='3', name='Animation')
        ET.SubElement(layer, 'CCutsceneElementAnim', guid='4', duration='60000', lockedToEnd='1',
                      anim=sequence['name'], originalDuration=str(max(1, sequence['end']-sequence['start'])))
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)

def wait_file(path, timeout=15):
    deadline = time.monotonic() + timeout
    previous = None
    while time.monotonic() < deadline:
        try:
            size = path.stat().st_size
            if size > 0 and size == previous: return
            previous = size
        except OSError: pass
        time.sleep(.15)
    raise TimeoutError(f'编辑器没有生成文件：{path}')

class EditorPreview:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.session = None
        self.process = None

    def status(self):
        config = self.root / 'editor-preview.json'
        values = json.loads(config.read_text(encoding='utf-8')) if config.exists() else {}
        exe = Path(values.get('executable', r'E:\StarCraft II\Support64\SC2Editor_x64.exe'))
        if exe.name.lower() != 'sc2editor_x64.exe':
            raise ValueError('配置必须指向 Support64/SC2Editor_x64.exe')
        return {'backend': 'SC2 editor model preview', 'executable': str(exe),
                'installed': exe.is_file(), 'connected': Channel().available(),
                'session': self.session, 'officialParityVerified': False}

    def open(self, path, sequence=0):
        with _LOCK:
            model = Path(path).resolve(strict=True)
            report = M3File(model).inspect()
            sequences = report['sequences']
            if type(sequence) is not int or sequence < 0 or sequence >= max(1, len(sequences)):
                raise ValueError('无效动画序列')
            config = self.status()
            if not config['installed']: raise FileNotFoundError(config['executable'])
            run = self.root / 'output' / ('editor-' + str(time.time_ns()))
            run.mkdir(parents=True)
            scene = run / 'preview.SC2Cutscene'
            selected = sequences[sequence] if sequences else None
            cutscene(scene, model, selected)
            packet(2, scene)  # Validate before launching or changing the preview.
            channel = Channel()
            if not channel.available():
                exe = Path(config['executable'])
                self.process = subprocess.Popen([str(exe), '-product', 'SC2', '-previewer'],
                    cwd=exe.parent.parent, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL)
                deadline = time.monotonic() + 45
                while not channel.available():
                    if self.process.poll() is not None: raise RuntimeError('编辑器在预览通道就绪前退出')
                    if time.monotonic() > deadline: raise TimeoutError('编辑器启动超时；请检查编辑器启动提示')
                    time.sleep(.2)
            self.session = None
            channel.send(2, scene)
            textures = []
            resolver = TextureResolver(model)
            for reference in report['textures']:
                found = resolver.resolve(reference)
                textures.append({'reference': reference, 'labCandidate': str(found) if found else None,
                                 'sha256': digest(found) if found else None})
            session = {'id': run.name, 'model': str(model), 'modelSha256': digest(model),
                       'cutscene': str(scene), 'sequenceRequested': sequence,
                       'sequenceNameRequested': selected['name'] if selected else None,
                       'editorExecutable': config['executable'], 'textures': textures,
                       'loadCommandConsumed': True, 'modelLoadVerified': False,
                       'openedAt': time.time(), 'officialParityVerified': False}
            (run / 'session.json').write_text(json.dumps(session, ensure_ascii=False, indent=2), encoding='utf-8')
            self.session = session
            return session

    def capture(self):
        with _LOCK:
            if not self.session: raise RuntimeError('请先把当前模型打开到官方编辑器预览')
            if digest(self.session['model']) != self.session['modelSha256']:
                raise RuntimeError('M3 已修改，请重新打开官方预览后再截图')
            run = self.root / 'output' / self.session['id']
            stamp = str(time.time_ns())
            jpg = run / ('frame-' + stamp + '.jpg')
            camera = run / ('camera-' + stamp + '.txt')
            channel = Channel()
            channel.send(7, camera); wait_file(camera)
            channel.send(6, jpg); wait_file(jpg)
            from PIL import Image
            png = jpg.with_suffix('.png')
            with Image.open(jpg) as source:
                source.load(); size = source.size; source.convert('RGB').save(png)
            result = {'backend': 'SC2 editor model preview', 'path': str(png),
                      'nativeJpeg': str(jpg), 'width': size[0], 'height': size[1],
                      'cameraFile': str(camera), 'cameraText': camera.read_text(encoding='utf-8-sig'),
                      'session': self.session, 'capturedAt': time.time(),
                      'officialFrameCaptured': True, 'officialParityVerified': False,
                      'limitations': ['时间、相机、灯光和随机种子未与 Lab 同步。',
                          '截图是编辑器当前预览；手动切换场景后需重新打开官方预览。',
                          '加载命令没有模型成功回执，请从图像确认模型；贴图列表是 Lab 候选，无法证明编辑器实际使用同一文件。']}
            png.with_suffix('.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
            return result
