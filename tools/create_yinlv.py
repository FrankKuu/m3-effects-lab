"""Rebuild the gh_yinlv Warcraft III effect as a native SC2 M3 asset."""

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.m3file import M3File
from app.textures import TextureResolver
from tools.create_floral_sword import Record, Writer

UNIT = 0.01
TRACK_TYPES = {
    'float': ('SDR3', 'sdr3', 5, 'REAL', 'f'),
    'vec2': ('SD2V', 'sd2v', 1, 'VEC2', '2f'),
    'vec3': ('SD3V', 'sd3v', 2, 'VEC3', '3f'),
    'quat': ('SD4Q', 'sd4q', 3, 'QUAT', '4f'),
}


def rotate(xyz, unit=1):
    x, y, z = xyz
    return [y * unit, -x * unit, z * unit]


def animation(obj, name):
    return next((track for track in obj['animations'] if track['name'] == name), None)


def rotation_keys(frames, values):
    result_frames = [frames[0]]
    result = [values[0]]
    # Disambiguate the near-180-degree spans before writing the M3 curve.
    for start, end, current in zip(frames, frames[1:], values[1:]):
        previous = result[-1]
        if sum(a*b for a, b in zip(previous, current)) < 0:
            current = [-v for v in current]
        midpoint = [a+b for a, b in zip(previous, current)]
        norm = math.hypot(*midpoint)
        result_frames.extend(((start+end)//2, end))
        result.extend(([v/norm for v in midpoint], current))
    return result_frames, result


def step_value(track, time, default):
    if track:
        for frame, value in reversed(list(zip(track['frames'], track['values']))):
            if time >= frame:
                return value[0]
    return default


def save_dds(blp, dds):
    with Image.open(blp) as source:
        pixels = source.convert('RGBA')
    levels = []
    while True:
        output = io.BytesIO()
        pixels.save(output, format='DDS', pixel_format='DXT5')
        levels.append(output.getvalue())
        if pixels.size == (1, 1):
            break
        pixels = pixels.resize(tuple(max(1, n // 2) for n in pixels.size), Image.Resampling.LANCZOS)
    header = bytearray(levels[0][:128])
    struct.pack_into('<I', header, 8, struct.unpack_from('<I', header, 8)[0] | 0x20000)
    struct.pack_into('<I', header, 20, len(levels[0]) - 128)
    struct.pack_into('<I', header, 28, len(levels))
    struct.pack_into('<I', header, 108, 0x401008)
    dds.write_bytes(header + b''.join(level[128:] for level in levels))
    with Image.open(dds) as check:
        check.load()
        assert check.getchannel('A').getextrema()[1] > 0, dds


def build(mdx, output):
    source = json.loads(subprocess.check_output(
        ['node', str(ROOT / 'tools/read_yinlv_mdx.cjs'), str(mdx)],
        cwd=ROOT, encoding='utf-8',
    ))
    assert source['version'] == 800
    assert len(source['geosets']) == 3 and len(source['particleEmitters2']) == 4
    sequences = sorted(source['sequences'], key=lambda seq: ['Birth', 'Stand', 'Death'].index(seq['name']))
    globals_ms = source['globalSequences']
    global_duration = math.lcm(*globals_ms)
    sakura = M3File(ROOT / 'creations/Assets/effects/sakura_fall/sakura_fall.m3')
    donor = M3File(ROOT / 'reference-library/Assets/effects/protoss/arbiter_purifier_coop_missile/'
                   'arbiter_purifier_coop_missile.m3')
    writer = Writer()
    model = Record(donor, 'MODL').clean()
    writer.records([model])
    bounds = [[-2, -2, -2], [2, 2, 9.2], 9.7]
    model.set(modelName=writer.string('Yinlv'), boundings=bounds,
              numberOfBonesToCheckForSkin=3, vFlags=0x1820261)
    local_tracks = [[] for _ in sequences]
    global_tracks = []
    next_id = 0x61000000

    def identify(record, field):
        nonlocal next_id
        aid = next_id
        next_id += 1
        record.animate(field, aid)
        return aid

    def add_global(record, field, kind, track, convert):
        assert track['interpolationType'] == 1 and track['globalSequenceId'] >= 0
        duration = globals_ms[track['globalSequenceId']]
        values = [convert(value) for value in track['values']]
        frames = track['frames']
        if kind == 'quat':
            frames, values = rotation_keys(frames, values)
        global_tracks.append((identify(record, field), kind, frames, values, duration))

    def add_local(record, field, kind, values):
        aid = identify(record, field)
        for tracks, seq in zip(local_tracks, sequences):
            start, end = seq['interval']
            frames, keys = values(start, end)
            tracks.append((aid, kind, frames, keys, end - start))

    bone_proto = Record(sakura, 'BONE').clean().set(
        parent=-1, flags=0x2800, location=[0, 0, 0], rotation=[0, 0, 0, 1], scale=[1, 1, 1], ar1=1,
    )
    bones, rest_positions = [], []

    def add_bone(name, pos, **fields):
        bones.append(bone_proto.clone().set(name=writer.string(name), location=pos, **fields))
        rest_positions.append(pos)
        return len(bones) - 1

    for node, name in zip(source['bones'], ('Outer floor ring', 'Inner floor ring', 'Spiral cage')):
        assert node['parentId'] == -1 and node['objectId'] == len(bones)
        pivot = rotate(source['pivotPoints'][node['objectId']], UNIT)
        scale = animation(node, 'KGSC')
        scale_value = scale['values'][0] if scale else [1, 1, 1]
        assert not scale or all(value == scale_value for value in scale['values'])
        i = add_bone(name, pivot, flags=0x2a07, scale=scale_value)
        add_global(bones[i], 'rotation', 'quat', animation(node, 'KGRT'),
                   lambda quat: [*rotate(quat[:3]), quat[3]])

    mat_proto = Record(sakura, 'MAT_').clean()
    layer_proto = Record(sakura, 'LAYR').clean()
    layers_by_block = {row['_block']: i for i, row in enumerate(sakura.entries('LAYR'))}
    layer_slots = {
        name: Record(sakura, 'LAYR', layers_by_block[ref['index']]).clean().set(flags=0)
        for name, ref in sakura.entries('MAT_')[0].items()
        if name.endswith('Layer') and isinstance(ref, dict) and ref.get('entries')
    }
    texture_refs = [
        writer.string('Assets/Textures/' + Path(t['path']).with_suffix('.dds').name)
        for t in source['textures']
    ]
    materials = []

    def add_material(name, texture, particle, uv_motion=None, visibility=None):
        mat = mat_proto.clone().set(name=writer.string(name), blendMode=3,
                                   flags=0x800000b8, specMult=0., depthBlendFalloff=0.)
        texture_flags = (source['textures'][texture]['wrapMode'] & 3) << 2
        layer = layer_proto.clone().set(
            imagePath=texture_refs[texture], flags=texture_flags, uvSource=6 if particle else 0,
            colorChannelSetting=0, brightMult=1., brightness=1., midtoneOffset=0.,
            uvOffset=[0, 0], uvAngle=[0, 0, 0], uvTiling=[1, 1], noiseAmp=0., noiseFreq=0.,
        )
        mask = layer.clone().set(colorChannelSetting=2)
        if uv_motion:
            for slot in (layer, mask):
                add_global(slot, 'uvOffset', 'vec2', uv_motion, lambda v: v[:2])
        if visibility:
            def opacity(start, end):
                value = step_value(visibility, start, 1.)
                return [0, end - start], [value, value]
            add_local(mask, 'brightness', 'float', opacity)
        for name, empty in layer_slots.items():
            if name not in ('diffuseLayer', 'alphaMaskLayer'):
                mat.set(**{name: writer.records([empty.clone()])})
        mat.set(diffuseLayer=writer.records([layer]), alphaMaskLayer=writer.records([mask]))
        materials.append(mat)
        return len(materials) - 1

    geometry_alpha = {a['geosetId']: animation(a, 'KGAO') for a in source['geosetAnimations']}
    vertices, faces, regions, batches = bytearray(), [], [], []
    for i, geo in enumerate(source['geosets']):
        material = source['materials'][geo['materialId']]
        assert len(material['layers']) == 1 and material['layers'][0]['filterMode'] == 4
        layer = material['layers'][0]
        uv_motion = None
        if layer['textureAnimationId'] >= 0:
            uv_motion = animation(source['textureAnimations'][layer['textureAnimationId']], 'KTAT')
        mat_id = add_material(('Outer ring', 'Inner ring', 'Spiral')[i], layer['textureId'],
                              False, uv_motion, geometry_alpha[i])
        assert geo['matrixGroups'] == [1] and geo['matrixIndices'] == [i]
        assert set(geo['vertexGroups']) == {0}
        points, normals, uvs = geo['vertices'], geo['normals'], geo['uvSets'][0]
        uv_scale = 2.
        count = len(points) // 3
        regions.append(Record(donor, 'REGN').set(
            firstVertexIndex=len(vertices) // 36, numberOfVertices=count,
            firstFaceVertexIndexIndex=len(faces), numberOfFaceVertexIndices=len(geo['faces']),
            numberOfBones=1, firstBoneLookupIndex=i, numberOfBoneLookupIndices=1,
            numberOfBoneWeightPairsPerVertex=1, rootBoneIndex=i, uvwMult=uv_scale, uvwOffset=0.,
        ))
        batches.append(Record(donor, 'BAT_').set(regionIndex=i, materialReferenceIndex=mat_id))
        for j in range(count):
            point = rotate(points[3*j:3*j+3], UNIT)
            normal = [min(255, max(0, round(127.5 + 127.5*v))) for v in rotate(normals[3*j:3*j+3])]
            uv = [round(v * 32768 / uv_scale) for v in uvs[2*j:2*j+2]]
            vertices.extend(struct.pack('<3f4B4B4B4B2h4B', *point, 255, 0, 0, 0, 0, 0, 0, 0,
                                        *normal, 255, 255, 255, 255, 255, *uv, 127, 0, 127, 255))
        faces.extend(geo['faces'])

    particle_proto = Record(sakura, 'PAR_').clean()
    particles = []
    for emitter, label in zip(source['particleEmitters2'], ('Rising rings', 'Violet glow', 'Pink motes', 'Violet motes')):
        assert emitter['filterMode'] == 1 and emitter['rows'] == emitter['columns'] == 1
        pivot = rotate(source['pivotPoints'][emitter['objectId']], UNIT)
        bone_id = add_bone(label, pivot, flags=0)
        mat_id = add_material(label, emitter['textureId'], True)
        for tail in ([False, True] if emitter['headOrTail'] == 2 else [emitter['headOrTail'] == 1]):
            speed = emitter['speed'] * UNIT
            variation = emitter['variation']
            spread = math.radians(emitter['latitude'])
            mid = emitter['timeMiddle']
            sizes = [2 * s * UNIT for s in emitter['segmentScaling']]
            colors = [[*(round(c * 255) for c in rgb), a]
                      for rgb, a in zip(emitter['segmentColors'], emitter['segmentAlphas'])]
            if tail:
                # A full second of tail stretch dominates the ring silhouette in M3.
                colors = [[*rgba[:3], round(rgba[3] * .15)] for rgba in colors]
            p = particle_proto.clone().set(
                boneIndex=bone_id, materialReferenceIndex=mat_id, indexPlusHighestIndex=len(particles)+1,
                additionalFlags=9, flags=0, maxParticles=128, partEmit=0, lodReduce=0,
                emissionAreaType=1, emissionAreaSize=[emitter['length'] * UNIT, emitter['width'] * UNIT, 0],
                emissionAreaRadius=0., emissionType=0, emissionAngleX=0., emissionAngleY=0.,
                emissionSpreadX=spread, emissionSpreadY=0. if emitter['flags'] & 0x20000 else spread,
                emissionRate=emitter['emissionRate'], emissionSpeed1=speed*(1-variation),
                emissionSpeed2=speed*(1+variation), lifespan1=emitter['lifeSpan'], lifespan2=emitter['lifeSpan'],
                zAcceleration=-emitter['gravity'] * UNIT, drag=0.,
                particleType=10 if tail else 0, lengthWidthRatio=.8 if tail else 1.,
                particleSizes1=sizes, particleSizes2=sizes, randomizeWithParticleSizes2=0,
                rotationValues1=[0, 0, 0], rotationValues2=[0, 0, 0], randomizeWithRotationValues2=0,
                initialColor1=colors[0], middleColor1=colors[1], finalColor1=colors[2],
                initialColor2=colors[0], middleColor2=colors[1], finalColor2=colors[2], randomizeWithColor2=0,
                sizeAnimationMiddle=mid, colorAnimationMiddle=mid, alphaAnimationMiddle=mid, alphaHoldTime=0.,
                colorSmoothingType=0, sizeSmoothingType=0, rotationSmoothingType=0,
                numberOfRows=1, numberOfColumns=1, rowHeight=1., columnWidth=1.,
                phase1StartImageIndex=0, phase1EndImageIndex=0, phase2StartImageIndex=0, phase2EndImageIndex=0,
                relativePhase1Length=mid,
            )
            visibility = animation(emitter, 'KP2V')
            rate = animation(emitter, 'KP2E')

            def rate_keys(start, end):
                times = {start, end}
                for track in (visibility, rate):
                    if track:
                        for frame in track['frames']:
                            if start < frame < end:
                                times.update((frame - 1, frame))
                frames = sorted(times)
                values = [step_value(visibility, t, 1.) *
                          step_value(rate, t, emitter['emissionRate']) for t in frames]
                return [t - start for t in frames], values

            add_local(p, 'emissionRate', 'float', rate_keys)
            particles.append(p)

    inverse = [Record(donor, 'IREF').set(matrix=[
        [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [-x, -y, -z, 1],
    ]) for x, y, z in rest_positions]
    division = Record(donor, 'DIV_').clean().set(
        faces=writer.numbers('U16_', 'H', faces), regions=writer.records(regions),
        objects=writer.records(batches),
        msec=writer.records([Record(donor, 'MSEC').clean().set(bounding=bounds)]),
    )
    model.set(vertices=writer.raw('U8__', 0, len(vertices), vertices), divisions=writer.records([division]),
              boneLookup=writer.numbers('U16_', 'H', range(3)), bones=writer.records(bones),
              absoluteInverseBoneRestPositions=writer.records(inverse), particles=writer.records(particles),
              standardMaterials=writer.records(materials), materialReferences=writer.records([
                  Record(donor, 'MATM').set(materialType=1, materialIndex=i)
                  for i in range(len(materials))
              ]))

    seqs, stcs, stgs, stss = [], [], [], []
    actions = [(seq['name'], seq['interval'][1]-seq['interval'][0], seq['nonLooping'], tracks)
               for seq, tracks in zip(sequences, local_tracks)]
    for i, (name, end, non_looping, channels) in enumerate(
        [*actions, ('GLStand', global_duration, 0, global_tracks)]
    ):
        concurrent = name == 'GLStand'
        seqs.append(Record(sakura, 'SEQS').clean().set(
            name=writer.string(name), animStartInMS=0, animEndInMS=end, flags=int(bool(non_looping)),
            boundingSphere=bounds,
        ))
        stc = Record(sakura, 'STC_').clean().set(
            name=writer.string(name + ('_loop' if concurrent else '_full')), runsConcurrent=int(concurrent),
            priority=12 if concurrent else 7, stsIndex=i, stsIndexCopy=i,
        )
        ids, refs = [], []
        if not concurrent:
            event = Record(sakura, 'EVNT').clean().set(name=writer.string('Evt_SeqEnd'))
            end_track = Record(sakura, 'SDEV').clean().set(
                frames=writer.numbers('I32_', 'i', [end]), flags=1, fend=end, keys=writer.records([event]),
            )
            stc.set(sdev=writer.records([end_track]))
            ids.append(104820057)
            refs.append(0)
        tracks_by_slot = {}
        for aid, kind, frames, values, duration in channels:
            tag, slot, code, key_tag, fmt = TRACK_TYPES[kind]
            track = Record(sakura, 'SDR3').clean()
            track.tag = tag
            keys = b''.join(struct.pack('<'+fmt, *(v if isinstance(v, list) else [v])) for v in values)
            track.set(frames=writer.numbers('I32_', 'i', frames), flags=int(concurrent or not non_looping),
                      fend=duration, keys=writer.raw(key_tag, 0, len(values), keys))
            rows = tracks_by_slot.setdefault(slot, [])
            ids.append(aid)
            refs.append((code << 16) | len(rows))
            rows.append(track)
        for slot, rows in tracks_by_slot.items():
            stc.set(**{slot: writer.records(rows)})
        id_ref = writer.numbers('U32_', 'I', ids)
        stc.set(animIds=id_ref, animRefs=writer.numbers('U32_', 'I', refs))
        stcs.append(stc)
        stss.append(Record(sakura, 'STS_').clean().set(animIds=id_ref))
        stgs.append(Record(sakura, 'STG_').clean().set(
            name=writer.string(name), stcIndices=writer.numbers('U32_', 'I', [i]),
        ))
    model.set(sequences=writer.records(seqs), sequenceTransformationCollections=writer.records(stcs),
              sequenceTransformationGroups=writer.records(stgs), sts=writer.records(stss))

    texture_dir = output / 'Assets/Textures'
    texture_dir.mkdir(parents=True, exist_ok=True)
    for tex in source['textures']:
        name = Path(tex['path']).name
        save_dds(mdx.parent / name, texture_dir / Path(name).with_suffix('.dds'))
    path = output / 'Assets/Models/gh_yinlv.m3'
    writer.save(path)
    exported = M3File(path)
    report = exported.inspect()
    assert len(exported.entries('REGN')) == len(batches) == 3
    assert len(report['particles']) == 5 and len(report['textures']) == 6
    resolver = TextureResolver(path)
    assert all(resolver.resolve(texture) for texture in report['textures'])
    assert [seq['name'] for seq in report['sequences']] == ['Birth', 'Stand', 'Death', 'GLStand']
    print(json.dumps(dict(
        model=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        vertices=len(vertices)//36, triangles=len(faces)//3, emitters=len(report['particles']),
        textures=report['textures'], sequences=report['sequences'],
    ), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mdx', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.mdx.resolve(), args.output.resolve())
