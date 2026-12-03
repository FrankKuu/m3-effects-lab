"""Verify packaged assets, visible mesh shading, and actual particle output."""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
exe = Path(sys.argv[1]).resolve()
stamp = str(time.time_ns())
records = []
for name, relative, seconds in [
    ('mesh', 'WhiteBox.m3', 0.5),
    ('particles', 'assets/models/storm_fx_fenix_base_laser_cast.m3', 0.4),
    # Real particle-only M3: DIV_ exists, but regions, batches, vertices and boneLookup are empty.
    ('region_uv', str(ROOT / 'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile_cursor_effect/aiur_voidtendril_voidzone_missile_cursor_effect.m3'), 0.5),
    ('mesh_emission', str(ROOT / 'reference-library/Assets/effects/neutral/aiur_voidtendril_voidzone_missile/aiur_voidtendril_voidzone_missile.m3'), .4),
    ('spline_beam', str(ROOT / 'reference-library/Assets/effects/protoss/alarak_coop_airattack_missile/alarak_coop_airattack_missile.m3'), 1),
    ('beam_endpoints', str(ROOT / 'reference-library/Assets/effects/protoss/alarak_attack_beam/alarak_attack_beam.m3'), 1),
    ('beam_strong_endpoints', str(ROOT / 'reference-library/Assets/effects/protoss/alarak_attack_beam_strong/alarak_attack_beam_strong.m3'), 1),
    ('legacy_beacon', str(ROOT / 'reference-library/Assets/ui/feedback/aibeaconassault/aibeaconassault.m3'), .4),
    ('particle_only', str(ROOT / 'reference-library/Assets/effects/protoss/adept_missile_impact/adept_missile_impact.m3'), 0.2),
    ('terrain_particles', str(ROOT / 'reference-library/Assets/effects/protoss/alarak_coop_empower_powerup/alarak_coop_empower_powerup.m3'), .3),
    ('radial_force', str(ROOT / 'reference-library/Assets/effects/terran/psioniclashchargeup/psioniclashchargeup.m3'), .5),
    ('fireball_priority', str(ROOT / 'reference-library/Assets/effects/zerg/ravager_artillery_missile_upgrade/ravager_artillery_missile_upgrade.m3'), .6),
    ('ground_projection', str(ROOT / 'reference-library/Assets/effects/protoss/sentry_purifier_energy_forcefield/sentry_purifier_energy_forcefield.m3'), 2),
    ('legacy_terrain_direction', str(ROOT / 'reference-library/Assets/effects/zerg/razorplague/razorplague.m3'), 2),
]:
    model = exe.parent / '_internal/examples' / relative
    command = [str(exe), str(model), '--render', f'{name}-{stamp}.png',
               '--time', str(seconds), '--diagnostics']
    if name in ('region_uv','mesh_emission','terrain_particles'):
        command += ['--sequence', '1']
    if name in ('spline_beam','beam_endpoints','beam_strong_endpoints'):
        command += ['--sequence', '2']
    if name == 'ground_projection':
        command += ['--ground', '--sequence', '1']
    if name == 'particles':
        command += ['--ui-screenshot', f'interface-{stamp}.png']
    run = subprocess.run(command, cwd=exe.parent, capture_output=True,
                         text=True, encoding='utf-8', timeout=120)
    assert run.returncode == 0, run.stderr + run.stdout
    result = json.loads(run.stdout)
    assert not result['missingTextures']
    assert result['diagnostics']['webglError'] == 0
    im = Image.open(result['path']).convert('RGB')
    lit = sum(1 for r, g, b in im.getdata() if max(r, g, b) > 40)
    assert lit > (10000 if name == 'mesh' else 100), (name, lit)
    assert result['diagnostics']['meshBatches'] > 0 if name == 'mesh' else result['liveParticles'] > 0
    if name == 'ground_projection':
        assert result['ground'] and result['projectionRevision']=='official-planar-projectors-20261002'
        assert result['diagnostics']['projections'][0]['drawCalls']==1
        assert result['diagnostics']['projections'][0]['intersectsGround']
    if name == 'region_uv':
        assert result['diagnostics']['regions'] == [{'regionUV': True, 'uvwMult': .5083333253860474, 'uvwOffset': .5083333253860474}]
    if name == 'particle_only':
        assert result['diagnostics']['meshBatches'] == 0, result
    if name == 'radial_force':
        emitter = result['diagnostics']['emitters'][0]
        assert emitter['forceCount'] == 1 and emitter['motion']['inward'] > 20, emitter
        assert max(abs(v) for axis in emitter['renderAxes'] for v in axis) > .001, emitter
    if name == 'fireball_priority':
        order=result['diagnostics']['transparentDrawOrder']
        assert [p['priority'] for p in order]==[0,1,2,10,10],order
        assert [p['kind'] for p in order]==['particle','particle','mesh','mesh','ribbon'],order
    if name == 'legacy_terrain_direction':
        emitters=result['diagnostics']['emitters']
        assert [e['additionalFlags'] for e in emitters]==[3,11,11,11,11,8,11,11]
        e=emitters[4]
        assert e['particleType']==6 and e['live']>45
        assert all(abs(a[2])<1e-9 for a in e['renderAxes'])
        assert emitters[1]['lifetimeRange'][1]-emitters[1]['lifetimeRange'][0]>.8
    if name == 'terrain_particles':
        diagnostics = result['diagnostics']
        assert diagnostics['geometry']['stride'] == 36
        assert diagnostics['geometry']['color'] == 24
        assert diagnostics['meshBatches'] >= 4
        emitter = diagnostics['emitters'][0]
        assert emitter['particleType'] == 5 and emitter['live'] > 0
        assert all(abs(axis[2]) < 1e-9 for axis in emitter['renderAxes'])
    if name in ('spline_beam','beam_endpoints','beam_strong_endpoints'):
        from ribbon_pixels import assert_beam_pixels
        assert result['ribbonRevision']=='official-planar-trails-20261002'
        assert result['ribbonSegments'] == (124 if name=='beam_strong_endpoints' else 62)
        assert_beam_pixels(im,result['camera'],result['diagnostics']['ribbons'])
    if name == 'mesh_emission':
        emitters=result['diagnostics']['emitters']
        assert [e['meshTriangles'] for e in emitters]==[0,960,960,960]
        for e in emitters[1:]:
            assert e['live']>0 and max(abs(v) for values in e['bounds'].values() for v in values)<2,e
        order=result['diagnostics']['drawOrder']
        assert order[0]['name']=='SunCore' and order[0]['mode']==0
    records.append({'case': name, 'litPixels': lit, 'result': result,
                    'sha256': hashlib.sha256(Path(result['path']).read_bytes()).hexdigest()})
report = ROOT / 'output/render-exe-validation.json'
report.write_text(json.dumps({'passed': True, 'officialParityVerified': False,
                             'records': records}, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'passed': True, 'report': str(report)}, ensure_ascii=False))
