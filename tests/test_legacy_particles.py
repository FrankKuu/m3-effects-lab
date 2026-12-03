"""Compare reader normalization with the original editor conversion oracle."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.m3file import M3File, normalize_particle_flags

oracle = json.loads((ROOT/'reverse/evidence/legacy-particles-oracle.json').read_text())
assert oracle['passed']
for case in oracle['cases']:
    original = dict(case['legacy'], flags=0x240000)
    normalized = normalize_particle_flags(original.copy(), 12)
    assert normalized['additionalFlags'] == case['additionalFlags']
    assert all(normalized[k] == v for k, v in original.items())
for version in (17, 18, 19, 20, 21, 22, 23, 24):
    for flags in (0, 1, 8, 15, 0x100):
        assert normalize_particle_flags(dict(additionalFlags=flags), version)['additionalFlags'] == flags
model = M3File(ROOT/'reference-library/Assets/effects/zerg/razorplague/razorplague.m3')
raw = model.entries('PAR_')
report = model.inspect()
assert [p['additionalFlags'] for p in report['particles']] == [3,11,11,11,11,8,11,11]
assert all('additionalFlags' not in p for p in raw)
assert [(p['_offset'],p['_block'],p['_version']) for p in report['particles']] == [(p['_offset'],p['_block'],p['_version']) for p in raw]
print('Passed 24 native conversion fixtures, modern flag preservation, and real legacy model inspection')
