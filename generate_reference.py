"""Generate exhaustive versioned field tables, keeping evidence separate."""
import json
from app.m3file import SCHEMA, ROOT

NOTES = {
 'boneIndex': '关联骨骼；发射器变换来源。',
 'materialReferenceIndex': '索引 MATM，不是直接索引 MAT_。',
 'additionalFlags': '位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。',
 'emissionRate': '连续发射率；先按动画时间求值，发射量保留小数余量。',
 'partEmit': '爆发数量；需处理时间步跨越的动画关键帧。',
 'lifespan1': '固定寿命或随机区间端点；生成时确定。', 'lifespan2': '随机寿命另一端。',
 'emissionSpeed1': '固定速度或随机区间端点。', 'emissionSpeed2': '随机初速度另一端。',
 'emissionAngleX': '方向角；生成代码执行角度到弧度转换。', 'emissionAngleY': '方向角；生成代码执行角度到弧度转换。',
 'unknownf21cc980': '已识别为 X 加速度 float。', 'unknown54b2bb52': '已识别为 Y 加速度 float。',
 'zAcceleration': 'Z 加速度，与 X/Y 一起参与运动。',
 'drag': 'CPU 阻力系数；乘质量倒数，并限制单步耗散。', 'mass': '质量；运行时存倒数。', 'mass2': '随机质量另一端。',
 'particleSizes1': '初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。', 'particleSizes2': '随机尺寸另一条三阶段曲线。',
 'rotationValues1': '三个寿命阶段的旋转值。', 'rotationValues2': '随机旋转另一组值。',
 'sizeAnimationMiddle': '尺寸中间时刻，归一化寿命。', 'colorAnimationMiddle': 'RGB 中间时刻。',
 'alphaAnimationMiddle': '透明度中间时刻。', 'rotationAnimationMiddle': '旋转中间时刻。',
 'sizeHoldTime': '保持区间半宽，区间 m-h 到 m+h。', 'colorHoldTime': 'RGB 保持区间半宽。',
 'alphaHoldTime': '透明度保持区间半宽。', 'rotationHoldTime': '旋转保持区间半宽。',
 'sizeSmoothingType': '0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。',
 'colorSmoothingType': 'RGB/透明度插值模式。', 'rotationSmoothingType': '旋转插值模式。',
 'noiseAmplitude': '噪声位移幅度；噪声函数尚未完整恢复。', 'noiseFrequency': '采样时间坐标使用 age × frequency。',
 'noiseCohesion': '参与采样坐标 t × cohesion + 随机相位。', 'noiseEdge': '出生初期幅度乘 t/edge，直到 t >= edge。',
 'windMultiplier': 'CPU 路径缩放场景风速，叠加到位移速度。',
 'maxParticles': '容量上限还受客户端缓冲预算限制。',
 'rotationFlags': '复合标志，除旋转还包含 XY 速度和继承缩放行为。',
 'trailingParticlesIndex': '子粒子系统索引。', 'trailingParticlesChance': '生成概率。',
 'trailingParticlesRate': '子粒子持续发射率；不等同于拉伸 billboard。',
 'numberOfColumns': '图集列数。', 'numberOfRows': '图集行数。', 'columnWidth': '单列 UV 宽度。', 'rowHeight': '单行 UV 高度。',
 'phase1StartImageIndex': '第一阶段起始帧。', 'phase1EndImageIndex': '第一阶段结束帧。',
 'phase2EndImageIndex': '第二阶段结束帧。', 'relativePhase1Length': '第一阶段比例；精确边界待 shader 核对。',
 'particleType': '决定几何类型，特殊枚举不能一律当普通 billboard。',
 'lengthWidthRatio': '类型相关参数，参与速度拉伸和尾长限制。',
 'usedModel': '模型粒子的模型路径引用。', 'copyIndices': '关联 PARC 发射器副本。',
 'flags': '功能标志；位名并非全部已经验证。', 'emissionType': '初速度方向生成模式。'
}

def main():
    evidence = {
      'build': 'SC2 5.0.15.96516',
      'method': 'Static disassembly; official visual parity has NOT been verified',
      'levels': {'binary':'Observed machine-code behavior; not a blanket guarantee', 'schema':'Community layout/name only', 'unverified':'Meaning not established'},
      'routines': [
        {'role':'PAR_ reference fixup','editorRva':'0x1CBA750','clientRva':'0x13488B0','normalizedInstructionCount':75},
        {'role':'life curve scalar evaluator','editorRva':'0x1C95C40','clientRva':'0x1323610','normalizedInstructionCount':192},
        {'role':'simulation classification','editorRva':'0x1DB0980','clientRva':'0x142A000','normalizedInstructionCount':27},
        {'role':'CPU simulation','editorRva':'0x1C96670','clientRva':'0x1324040'},
        {'role':'drawing constants','editorRva':'0x1C94980','clientRva':'0x1322350'}],
      'corrections': {
        'additionalFlags.0x8': {'canonicalName':'worldSpaceParticles','legacyName':'trailingEnabled','evidence':'editor 0x1C986A0 position branch; 0x1C94AEC matrix branch'},
        'unknownf21cc980': {'canonicalName':'xAcceleration','offsetV24':'0xB0','evidence':'editor 0x1C96BF3'},
        'unknown54b2bb52': {'canonicalName':'yAcceleration','offsetV24':'0xB4','evidence':'editor 0x1C96C06'},
        'rotationFlags.0x8': {'canonicalName':'particleVelocityXYOnly','evidence':'editor 0x1BDBDF7..0x1BDBEA3'},
        'flags.0x10000000': {'canonicalName':'forceCPUSimulation','evidence':'classification mask 0x10480003; name corroborated by Max importer'},
        'Bezier': {'evidence':'editor 0x1C90900 converts serialized middle value to a control point'},
        'BezierTiming': {'evidence':'editor 0x1BD7CC0..0x1BD7E63 also passes sizeAnimationMiddle to rotation/color Bezier preprocessing'}},
      'renderer': {'officialParityVerified':False,'stepSeconds':1/120,
        'randomGenerator':'LCG for repeatable Lab previews; NOT the recovered SC2 PRNG',
        'limitations':['Advanced shapes, noise, force fields, collisions and model particles incomplete',
                       'Ribbon geometry is a basic preview, not full SC2 implementation',
                       'Materials use a subset of engine shading',
                       'Atlas boundaries, orientation and GPU shader parity unverified',
                       'No CASC reader; provide extracted textures',
                       'Authoring edits template emitters; arbitrary new topology/emitters not supported']}}
    (ROOT/'schemas/semantics.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
    tables = {}
    for tag in ['PAR_','PARC','RIB_','FOR_']:
        for v in SCHEMA.nodes[tag].findall('versions/version'):
            version=int(v.attrib['number'])
            try:fields,size=SCHEMA.layout(tag,version)
            except ValueError:continue
            tables[f'{tag}v{version}']={'size':size,'fields':fields}
    (ROOT/'schemas/layouts.json').write_text(json.dumps(tables,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# M3 粒子字段索引','', '由 `generate_reference.py` 从冻结结构定义生成。偏移是**对应版本结构内的字节偏移**，不是文件偏移。','',
           '`binary`：相关行为有 build 96516 指令依据，不代表所有取值已验收；`schema`：只有第三方定义；`unverified`：语义未知。','',
           'API 颜色数组使用 RGBA；文件 COL 存储顺序为 BGRA。未知字段保留原值，不进行猜测。','']
    for key,entry in tables.items():
        lines += [f'## {key} · {entry["size"]} 字节','','| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |','|---:|---:|---|---|---|---|']
        for f in entry['fields']:
            name=f['name'];ispar=key.startswith('PAR_')
            level='binary' if ispar and name in NOTES else ('unverified' if name.startswith('unknown') else 'schema')
            note=NOTES.get(name,'尚未逐字段验证运行语义。') if ispar else '第三方结构定义，尚未逐字段追踪客户端。'
            lines.append(f'| `0x{f["offset"]:03X}` | {f["size"]} | `{name}` | {f.get("type","bytes")} | {level} | {note} |')
        lines.append('')
    (ROOT/'docs/FIELD_INDEX.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Generated',len(tables),'versioned layouts')

if __name__ == '__main__': main()
