"""Native light recolor coverage: these lights are invisible to the Lab renderer."""
from pathlib import Path
import copy
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.m3file import M3File

source = M3File(ROOT / 'reference-library/Assets/effects/protoss/alarak_malash_storm/alarak_malash_storm.m3')
dest = ROOT / 'creations/Assets/effects/blue_malash_storm'
model = M3File(dest / 'blue_malash_storm.m3')
before, after = source.entries('LITE'), model.entries('LITE')
assert len(before) == len(after) == 6
for old, new in zip(before, after):
    assert new['lightType'] == 1
    assert new['lightColor']['header']['animFlags'] & 6 == 0
    for axis, expected in zip('xyz', (90/255, 190/255, 1)):
        assert math.isclose(new['lightColor']['initValue'][axis], expected, abs_tol=1e-7)
    # Preserve intensity tracks, bone attachments, falloff, flags, specular,
    # animation reference headers and null values exactly as in the source.
    unchanged = copy.deepcopy(new)
    unchanged['lightColor']['initValue'] = old['lightColor']['initValue']
    for key in ('_offset', '_block'):
        unchanged.pop(key, None)
    expected = {k: v for k, v in old.items() if k not in ('_offset', '_block')}
    assert unchanged == expected
assert model.inspect()['sequences'] == source.inspect()['sequences']
print(json.dumps(dict(passed=True, nativePointLights=6, color=[90,190,255], otherLightFieldsPreserved=True)))
