"""Versioned M3 reader and byte-preserving parameter editor.

Structure layout comes from the bundled community schema. Semantic corrections
are recorded separately; an unknown field is never guessed or silently zeroed.
"""
from __future__ import annotations
import hashlib
import math
import re
import struct
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIMITIVES = {'float': 'f', 'uint32': 'I', 'int32': 'i', 'uint16': 'H',
              'int16': 'h', 'uint8': 'B', 'int8': 'b', 'fixed8': 'B', 'tag': '4s'}


class Schema:
    def __init__(self, path=ROOT / 'schemas/structures.xml'):
        self.nodes = {s.attrib['name']: s for s in ET.parse(path).getroot().findall('structure')}

    def split_type(self, name):
        if name in self.nodes:
            return name, 0
        match = re.fullmatch(r'(.+)V(\d+)', name)
        if match and match[1] in self.nodes:
            return match[1], int(match[2])
        raise ValueError(f'Unknown structure {name}')

    @lru_cache(maxsize=None)
    def layout(self, name, version=0):
        node = self.nodes[name]
        versions = {int(v.attrib['number']): int(v.attrib['size']) for v in node.findall('versions/version')}
        if version not in versions:
            raise ValueError(f'Unsupported {name} version {version}')
        fields, offset = [], 0
        for f in node.findall('fields/field'):
            a = dict(f.attrib)
            if version < int(a.get('since-version', '-1')) or version > int(a.get('till-version', '99999')):
                continue
            kind = a.get('type')
            if 'size' in a:
                size = int(a['size'])
            elif kind in PRIMITIVES:
                size = struct.calcsize('<' + PRIMITIVES[kind])
            else:
                sub, ver = self.split_type(kind)
                size = self.layout(sub, ver)[1]
            a.update(offset=offset, size=size)
            a['bits'] = [dict(b.attrib) for b in f.findall('bits/bit')]
            fields.append(a)
            offset += size
        if offset != versions[version]:
            raise ValueError(f'Schema size mismatch: {name} v{version}: {offset} != {versions[version]}')
        return fields, offset

    def decode(self, data, name, version, offset):
        fields, size = self.layout(name, version)
        if offset < 0 or offset + size > len(data):
            raise ValueError(f'Truncated {name} at {offset}')
        result = {}
        for f in fields:
            pos, kind = offset + f['offset'], f.get('type')
            if kind in PRIMITIVES:
                value = struct.unpack_from('<' + PRIMITIVES[kind], data, pos)[0]
                if isinstance(value, bytes): value = value[::-1].decode('ascii')
            elif kind:
                sub, ver = self.split_type(kind)
                value = self.decode(data, sub, ver, pos)
            else:
                value = {'hex': bytes(data[pos:pos+f['size']]).hex()}
            result[f['name']] = value
        return result


SCHEMA = Schema()


def normalize_particle_flags(particle, version):
    """Expose runtime switches without changing the serialized PAR_ bytes."""
    particle['sourceVersion'] = version
    # SC2Editor 96516 RVA 1cc2870: pre-v17 stores these as four uint32s.
    if version < 17:
        names = ('randomizeWithEmissionSpeed2', 'randomizeWithLifespan2',
                 'randomizeWithMass2', 'trailingEnabled')
        particle['additionalFlags'] = sum(1 << bit for bit, name in enumerate(names)
                                          if particle[name])
    return particle


def json_safe(value):
    if isinstance(value, float) and not math.isfinite(value): return None
    if isinstance(value, dict): return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [json_safe(v) for v in value]
    return value


class M3File:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.data = self.path.read_bytes()
        if len(self.data) < 24 or self.data[:4] != b'43DM':
            raise ValueError('Expected a little-endian MD34 .m3 file')
        index_offset, count = struct.unpack_from('<II', self.data, 4)
        if count > 1000000 or index_offset < 24 or index_offset + count * 16 > len(self.data):
            raise ValueError('Invalid M3 index table')
        self.blocks = []
        for i in range(count):
            tag, offset, entries, version = struct.unpack_from('<4sIII', self.data, index_offset + i * 16)
            tag = tag[::-1].decode('ascii')
            if offset > len(self.data): raise ValueError('Block offset outside file')
            self.blocks.append(dict(tag=tag, offset=offset, entries=entries, version=version))

    def entries(self, tag):
        result = []
        for index, b in enumerate(self.blocks):
            if b['tag'] != tag: continue
            _, stride = SCHEMA.layout(tag, b['version'])
            if b['entries'] * stride > len(self.data) - b['offset']:
                raise ValueError(f'{tag} array outside file')
            for j in range(b['entries']):
                obj = SCHEMA.decode(self.data, tag, b['version'], b['offset'] + j * stride)
                obj['_version'] = b['version']
                obj['_offset'] = b['offset'] + j * stride
                obj['_block'] = index
                result.append(obj)
        return result

    def deref(self, ref):
        count = ref.get('entries', 0)
        if not count: return []
        index = ref['index']
        if not 0 <= index < len(self.blocks): raise ValueError('Reference index outside table')
        b = self.blocks[index]
        if count > b['entries']: raise ValueError('Reference count outside block')
        tag = b['tag']
        if tag in ('CHAR', 'SCHR'):
            raw = self.data[b['offset']:b['offset']+count]
            return raw.rstrip(b'\0').decode('utf-8', 'replace')
        return self.entries_for_block(index, count)

    def entries_for_block(self, index, count=None):
        b = self.blocks[index]
        _, size = SCHEMA.layout(b['tag'], b['version'])
        return [SCHEMA.decode(self.data, b['tag'], b['version'], b['offset']+i*size)
                for i in range(b['entries'] if count is None else count)]

    def inspect(self):
        particles = [normalize_particle_flags(p, p['_version']) for p in self.entries('PAR_')]
        ribbons = self.entries('RIB_')
        forces = []
        for block_index, block in enumerate(self.blocks):
            if block['tag'] != 'FOR_': continue
            for force in self.entries_for_block(block_index):
                force['sourceVersion'] = block['version']
                force['sourceFlags'] = force['flags']
                # Official v1 -> v2 conversion, SC2Editor 96516 RVA 1cc52c0.
                if block['version'] < 2: force['flags'] |= 0x18
                forces.append(force)
        for p in particles:
            # PAR +0x30c..0x314 in v24: authored direction for oriented particles.
            # 1c986a0 case 5 projects this vector onto the terrain plane.
            p['facingDirection'] = list(struct.unpack('<2f', bytes.fromhex(p['unknown11']['hex']))) + [p['unknownFloat7']]
            for key in ('unknownf21cc980', 'unknown54b2bb52'):
                p[{'unknownf21cc980': 'xAcceleration', 'unknown54b2bb52': 'yAcceleration'}[key]] = struct.unpack('<f', bytes.fromhex(p[key]['hex']))[0]
            # Older PAR_ layouts (including v12) predate mesh emission regions.
            # A missing field means no regions; present references still get validated.
            p['emissionRegionIndices'] = [v['value'] for v in self.deref(p.get('emissionRegions', {}))]
            p['spawnPointValues'] = self.deref(p['spawnPoints'])
            p['usedModelPath'] = self.deref(p['usedModel'])
        # SRIB's first 48 bytes are four float3 control points, not a length anim ref.
        # SC2Editor 96516 RVA 1c9d760 / 1be42d0; keep the community schema intact.
        for p in ribbons:
            p['endPointValues'] = self.deref(p['endPoints'])
            ref = p['endPoints']
            if ref.get('entries'):
                block = self.blocks[ref['index']]
                if block['tag'] != 'SRIB' or block['version'] != 0:
                    raise ValueError('Unsupported spline ribbon endpoint layout')
                for i, endpoint in enumerate(p['endPointValues']):
                    raw = struct.unpack_from('<12f', self.data, block['offset'] + i * 272)
                    endpoint['controlPoints'] = [list(raw[k:k+3]) for k in range(0, 12, 3)]
                    endpoint['startTangentScale'] = endpoint['unknown3']
                    endpoint['endTangentScale'] = endpoint['unknown4']
        materials = self.entries('MAT_')
        displacement_materials = self.entries('DIS_')
        for m in materials + displacement_materials:
            m['nameText'] = self.deref(m['name'])
            for key, val in list(m.items()):
                if isinstance(val, dict) and 'index' in val and (key.endswith('Layer') or key.startswith('normalBlendMask') and key != 'normalBlendMaskFactor' or key.startswith('normalBlendNormal')):
                    layers = self.deref(val)
                    for layer in layers:
                        layer['path'] = self.deref(layer['imagePath']) or ''
                    m[key] = layers
        for m in materials:
            m['normalBlendFactors'] = self.deref(m['normalBlendMaskFactor']) if m.get('normalBlendMaskFactor', {}).get('entries') else []
        composites = self.entries('CMP_')
        for m in composites: m['sections'] = self.deref(m['sections'])
        textures = sorted({name for x in self.entries('LAYR') if x['imagePath']['entries'] for name in [self.deref(x['imagePath'])] if name})
        sequences = [dict(name=self.deref(s['name']), start=s['animStartInMS'], end=s['animEndInMS']) for s in self.entries('SEQS')]
        report = dict(path=str(self.path), name=self.path.name, sha256=hashlib.sha256(self.data).hexdigest(),
                      blocks=self.blocks, particles=particles, ribbons=ribbons, forces=forces, projections=self.entries('PROJ'), materials=materials, billboards=self.entries('BBSC'),
                      displacementMaterials=displacement_materials, composites=composites, materialReferences=self.entries('MATM'), textures=textures,
                      bounds=self.entries('MODL')[0]['boundings'],layers=self.entries('LAYR'),
                      sequences=sequences, warnings=self.warnings(particles, ribbons, materials, forces))
        return json_safe(report)

    def warnings(self, particles, ribbons, materials, forces=()):
        warnings = []
        for i, material in enumerate(materials):
            if material['_version'] >= 17 and not material['flags'] & 0x80000000:
                warnings.append(f'MAT_[{i}] geometryVisible 未启用：不绘制使用该材质的网格、粒子和条带')
        for i, p in enumerate(particles):
            flags = p['flags']
            checks = [(flags & 6, '场景碰撞'), (flags & 0x400000, '模型粒子'),
                      (flags & 0x80000, '子粒子拖尾'), (p.get('noiseAmplitude', 0) != 0, '客户端噪声算法'),
                      (p.get('worldForceChannels', 0), '外部世界力场'),
                      (any(f['channels'] & p.get('localForceChannels', 0) and
                           (f['type'] != 1 or f['shape'] != 0 or f['flags'] & 2) for f in forces), '非球形径向力场/高度梯度'),
                      (p['emissionAreaType'] not in (0,1,2,3,4,7), '高级发射形状'),
                      (p['particleType'] not in (0, 1, 5, 6, 7, 10), '特殊粒子朝向'),
                      (flags & 0x1000000, '父对象时间缩放'),
                      (flags & 0x40, '继承父级速度'),(flags & 0x4000000,'初始化预模拟'),
                      (flags & 0x20000, '地图重力'),(p.get('windMultiplier',0)!=0,'场景风'),
                      (p.get('killSphere',0)!=0,'死亡球'),(p.get('copyIndices',{}).get('entries',0),'发射器副本'),
                      (flags & 0x10,'发射区裁剪')]
            for active, feature in checks:
                if active: warnings.append(f'PAR_[{i}] {feature}：尚未验证与 SC2 一致')
        if any(b['billboardType']!=6 for b in self.entries('BBSC')): warnings.append('BBSC：类型 6 以外的 billboard 行为仍待还原')
        if materials: warnings.append('材质已接入官方标准层公式；场景深度淡出、环境层、视差、Fresnel方向变换和引擎光照尚未对齐；默认UV矩阵已按原始指令验证；其他UV投影模式与法线格式选择仍待对照')
        unsupported = sorted({r['materialType'] for r in self.entries('MATM') if r['materialType'] not in (1, 2, 3)})
        if unsupported: warnings.append(f'尚未渲染的材质类型：{unsupported}；扭曲/体积/地形需要专用场景通道')
        if self.entries('DIS_'): warnings.append('位移材质：已支持普通、尾迹和定向粒子的背景折射；当前使用 alpha/green 法线编码；网格/条带位移、其他法线格式、场景深度修正及完整透明排序仍待还原')
        if ribbons: warnings.append('RIB_：支持 billboard 端点样条和官方噪声；力场、参数随机变化及其他条带截面尚未完整实现，未通过 SC2 像素对照验收')
        if forces: warnings.append('FOR_：已支持粒子本地通道球形径向力、距离衰减及 v1 启用标志升级；原始指令核验不包含非单位骨骼缩放和完整引擎画面对照')
        if any(p['particleType'] in (5,6) for p in particles): warnings.append('地面定向粒子：使用水平地面法线；尚未支持地图地形法线采样')
        if self.entries('PROJ'): warnings.append('PROJ：已支持启用地面时的正交盒投影、骨骼变换、UV动画和高度衰减；透视投影、模型接收面、静态残留和独立投影寿命尚未还原')
        if any(b['tag']=='CMP_' for b in self.blocks): warnings.append('复合材质：逐层合成预览，尚未通过 SC2 对照验收')
        warnings.append('当前为研究预览版；自渲染通过不代表与 SC2 官方画面一致')
        return warnings

    def patch_particles(self, edits, output, tag="PAR_"):
        output = Path(output).resolve()
        if output == self.path: raise ValueError('Source overwrite is disabled; choose a new output path')
        if output.exists(): raise ValueError('Output already exists; use a new filename')
        data = bytearray(self.data)
        if tag not in ('PAR_','MAT_','LAYR'): raise ValueError('Unsupported edit block')
        parts = self.entries(tag)
        changed = []
        for edit in edits:
            index = edit['index']
            if not isinstance(index, int) or not 0 <= index < len(parts): raise ValueError('Invalid emitter index')
            p = parts[index]
            fields = {f['name']: f for f in SCHEMA.layout(tag, p['_version'])[0]}
            for name, value in edit['fields'].items():
                if name in ('lifespan1','lifespan2','mass','mass2') and (not isinstance(value,(int,float)) or value <= 0): raise ValueError(f'{name} must be positive')
                if name in ('emissionRate','drag','maxParticles') and (not isinstance(value,(int,float)) or value < 0): raise ValueError(f'{name} must be nonnegative')
                if name.endswith('AnimationMiddle') and (not isinstance(value,(int,float)) or not 0 < value < 1): raise ValueError(f'{name} must be strictly between zero and one')
                alias = {'xAcceleration':'unknownf21cc980', 'yAcceleration':'unknown54b2bb52'}
                f = fields.get(alias.get(name, name))
                if not f: raise ValueError(f'Unknown field: {name}')
                pos, kind = p['_offset'] + f['offset'], f.get('type', '')
                if kind.endswith('AnimationReference') or 'AnimationReferenceV' in kind:
                    if 'Header' in kind: raise ValueError('Raw animation headers cannot be edited')
                    sub, ver = SCHEMA.split_type(kind)
                    inner = {x['name']:x for x in SCHEMA.layout(sub, ver)[0]}
                    # Explicit static override: detach the old animated channel.
                    struct.pack_into('<HHI', data, pos, 0, 0, 0xffffffff)
                    init = inner['initValue']
                    self._pack_value(data, pos+init['offset'], init['type'], value)
                elif kind in PRIMITIVES:
                    if name in ('boneIndex', 'materialReferenceIndex'):
                        limit = len(self.entries('BONE' if name=='boneIndex' else 'MATM'))
                        if not isinstance(value, int) or not 0 <= value < limit: raise ValueError(f'{name} outside table')
                    self._pack_value(data, pos, kind, value)
                elif name in alias:
                    self._pack_value(data, pos, 'float', value)
                else: raise ValueError(f'{name}: reference/unknown byte edits are not supported')
                changed.append(dict(emitter=index, field=name, value=value))
        output.parent.mkdir(parents=True, exist_ok=True)
        # All validation precedes writing; exclusive creation protects existing work.
        with output.open('xb') as f: f.write(data)
        reopened = M3File(output)
        return dict(path=str(output), changes=changed, sha256=hashlib.sha256(data).hexdigest(),
                    bytesChanged=sum(a != b for a,b in zip(self.data,data)),
                    emitters=len(reopened.entries('PAR_')))

    @staticmethod
    def _pack_value(data, pos, kind, value):
        if kind in PRIMITIVES:
            if not isinstance(value, (int, float)) or not math.isfinite(value): raise ValueError('Expected finite numeric value')
            struct.pack_into('<'+PRIMITIVES[kind], data, pos, value)
        else:
            name, version = SCHEMA.split_type(kind)
            fields, _ = SCHEMA.layout(name, version)
            if not isinstance(value, list) or len(value) != len(fields): raise ValueError(f'{kind} requires {len(fields)} components')
            if name == 'COL':
                rgba=dict(zip(('red','green','blue','alpha'),value))
                value=[rgba[f['name']] for f in fields]
            for f, component in zip(fields,value): M3File._pack_value(data,pos+f['offset'],f['type'],component)
