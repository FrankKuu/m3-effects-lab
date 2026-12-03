import sys,tempfile,unittest,struct,xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.native_engine import packet,cutscene,EditorPreview
ROOT=Path(__file__).resolve().parents[1]
class EditorTests(unittest.TestCase):
    def test_official_wire_format(self):
        self.assertEqual(packet(6,r'D:\a.jpg'),b'3'+struct.pack('<I',6)+b'D:\\a.jpg\0\0'+b'\0'*4)
    def test_invalid_commands_and_paths(self):
        for command,path in [(0,'x'),(6,'a\0b'),(6,'x'*260),(2,'中'*90)]:
            with self.assertRaises(ValueError):packet(command,path)
    def test_xml_escaping_and_animation_duration(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'output') as folder:
            output=Path(folder)/'preview.SC2Cutscene'
            cutscene(output,Path('A&B.m3'),{'name':'Stand & Test','start':100,'end':2433})
            root=ET.parse(output).getroot();actor=root.find('CCutsceneNodeActor')
            self.assertEqual(actor.get('modelPath'),'A&B.m3')
            anim=actor.find('CCutsceneNodeAnimLayer/CCutsceneElementAnim')
            self.assertEqual(anim.get('originalDuration'),'2333')
            self.assertEqual(anim.get('anim'),'Stand & Test')
    def test_refuses_unopened_or_changed_model(self):
        editor=EditorPreview(ROOT)
        with self.assertRaises(RuntimeError):editor.capture()
        editor.session={'model':__file__,'modelSha256':'changed'}
        with patch('app.native_engine.Channel') as channel:
            with self.assertRaisesRegex(RuntimeError,'M3'):editor.capture()
            channel.assert_not_called()
if __name__=='__main__':unittest.main()
