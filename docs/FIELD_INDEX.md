# M3 粒子字段索引

由 `generate_reference.py` 从冻结结构定义生成。偏移是**对应版本结构内的字节偏移**，不是文件偏移。

`binary`：相关行为有 build 96516 指令依据，不代表所有取值已验收；`schema`：只有第三方定义；`unverified`：语义未知。

API 颜色数组使用 RGBA；文件 COL 存储顺序为 BGRA。未知字段保留原值，不进行猜测。

## PAR_v10 · 1304 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x01C` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x030` | 4 | `randomizeWithEmissionSpeed2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `randomizeWithLifespan2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B4` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B8` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0BC` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0C0` | 80 | `unknown5289d695` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x110` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x124` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x150` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x154` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x158` | 4 | `trailingEnabled` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x15C` | 16 | `unknownb379688d` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x16C` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x170` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x174` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x178` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x17C` | 8 | `unknown406560aa` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x184` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x188` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x19C` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A0` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1C4` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1E8` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x1FC` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x210` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x214` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x218` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x23C` | 40 | `unknown71001416` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x264` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x268` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x27C` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x290` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A4` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2A8` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2B8` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2B9` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2BA` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2BB` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2BC` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2C0` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2C2` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2C4` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2C8` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2CC` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2D0` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x2E4` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x2E8` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x2EC` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x2F4` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x2F8` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2FC` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x310` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x324` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x328` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x33C` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x350` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x354` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x368` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x37C` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x380` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x394` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3A8` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3AC` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C0` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3D4` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3D8` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3E4` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3E8` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3EC` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3F8` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3FC` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x404` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x418` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x42C` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x430` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x43C` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x440` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x444` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x450` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x454` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x45C` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x464` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x468` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x47C` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x480` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x484` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x498` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x49C` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x4A8` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x4AC` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x4B0` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x4B4` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x4BC` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C0` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C4` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C8` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4DC` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x4E0` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x4E4` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x4F8` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x4FC` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x500` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x50C` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v11 · 1308 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x01C` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x030` | 4 | `randomizeWithEmissionSpeed2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `randomizeWithLifespan2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B4` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B8` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0BC` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0C0` | 80 | `unknown5289d695` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x110` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x124` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x150` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x154` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x158` | 4 | `trailingEnabled` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x15C` | 16 | `unknownb379688d` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x16C` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x170` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x174` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x178` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x17C` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x180` | 8 | `unknown406560aa` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x188` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x18C` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A0` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A4` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1C8` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1EC` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x200` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x214` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x218` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x21C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x240` | 40 | `unknown71001416` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x268` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x26C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x280` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x294` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2AC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2BC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2BD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2BE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2BF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2C0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2C4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2C6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2C8` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2CC` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2D0` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2D4` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x2EC` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x2F0` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x2F8` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x2FC` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x328` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x32C` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x340` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x354` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x358` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x36C` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x380` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x384` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x398` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3AC` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3B0` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C4` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3D8` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3DC` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x3E4` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3E8` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3EC` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3F0` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3FC` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x408` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x41C` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x430` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x434` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x43C` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x440` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x444` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x448` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x454` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x460` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x468` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x47C` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x480` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4A0` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x4AC` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x4B0` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x4B4` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x4B8` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x4C0` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C4` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C8` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4CC` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4E0` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x4E4` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x4E8` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x4FC` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x500` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x504` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x510` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v12 · 1316 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x01C` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x030` | 4 | `randomizeWithEmissionSpeed2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `randomizeWithLifespan2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B4` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B8` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0BC` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0C0` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C4` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C8` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0CC` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0D0` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x0F4` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x118` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x12C` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x140` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x154` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x158` | 4 | `randomizeWithMass2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x15C` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x160` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x164` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x168` | 4 | `trailingEnabled` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x16C` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x16E` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x178` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x17C` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x180` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x184` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x188` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x18C` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A0` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A4` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1C8` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1EC` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x200` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x214` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x218` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x21C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x240` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x244` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x268` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x26C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x280` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x294` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2AC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2BC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2BD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2BE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2BF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2C0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2C4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2C6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2C8` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2CC` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2D0` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2D4` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2D8` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2DC` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x2F0` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x2F4` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x2F8` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x304` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x308` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x330` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x334` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x35C` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x360` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x388` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x38C` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B4` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3B8` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3E4` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x3EC` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3F0` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x3F8` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x410` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x424` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x43C` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x444` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x448` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x450` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x468` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x47C` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4A4` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4A8` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x4B4` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x4B8` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x4BC` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x4C0` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x4C8` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4CC` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4D0` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4D4` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4E8` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x4EC` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x4F0` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x504` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x508` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x50C` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x518` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v17 · 1460 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 4 | `additionalFlags` | uint32 | binary | 位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。 |
| `0x00C` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x020` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B4` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0B8` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0BC` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C0` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C4` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0C8` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0CC` | 4 | `sizeHoldTime` | float | binary | 保持区间半宽，区间 m-h 到 m+h。 |
| `0x0D0` | 4 | `colorHoldTime` | float | binary | RGB 保持区间半宽。 |
| `0x0D4` | 4 | `alphaHoldTime` | float | binary | 透明度保持区间半宽。 |
| `0x0D8` | 4 | `rotationHoldTime` | float | binary | 旋转保持区间半宽。 |
| `0x0DC` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x100` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x124` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x160` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x164` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x168` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x16C` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x178` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x17C` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x180` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x184` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x188` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x18C` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x190` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A4` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A8` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1CC` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1F0` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x204` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x218` | 12 | `emissionRegions` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x224` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x228` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x22C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x250` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x254` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x278` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x27C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x290` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A4` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2B8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2BC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2CC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2CD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2CE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2CF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2D0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2D4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2D6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2D8` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2DC` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2E0` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E4` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2EC` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x304` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x308` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x310` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 4 | `unknown5AddedV21` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x318` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x330` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x344` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x35C` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x370` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x388` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x39C` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B4` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C8` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x414` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x418` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x41C` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x420` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x424` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x47C` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x498` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A0` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A4` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4B8` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4BC` | 4 | `colorSmoothingType` | uint32 | binary | RGB/透明度插值模式。 |
| `0x4C0` | 4 | `sizeSmoothingType` | uint32 | binary | 0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。 |
| `0x4C4` | 4 | `rotationSmoothingType` | uint32 | binary | 旋转插值模式。 |
| `0x4C8` | 20 | `unknown22856fde` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4DC` | 28 | `unknownb35ad6e1` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x4F8` | 36 | `unknown686e5943` | Vector3AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x51C` | 28 | `unknown18a90564` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x538` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x544` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x548` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x54C` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x550` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x558` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x55C` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x560` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x564` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x578` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x57C` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x580` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x594` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x598` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x59C` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x5A8` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v18 · 1464 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 4 | `additionalFlags` | uint32 | binary | 位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。 |
| `0x00C` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x020` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B4` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0B8` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0BC` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C0` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C4` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0C8` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0CC` | 4 | `sizeHoldTime` | float | binary | 保持区间半宽，区间 m-h 到 m+h。 |
| `0x0D0` | 4 | `colorHoldTime` | float | binary | RGB 保持区间半宽。 |
| `0x0D4` | 4 | `alphaHoldTime` | float | binary | 透明度保持区间半宽。 |
| `0x0D8` | 4 | `rotationHoldTime` | float | binary | 旋转保持区间半宽。 |
| `0x0DC` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x100` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x124` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x160` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x164` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x168` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x16C` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x178` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x17C` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x180` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x184` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x188` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x18C` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x190` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A4` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A8` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1CC` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1F0` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x204` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x218` | 12 | `emissionRegions` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x224` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x228` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x22C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x250` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x254` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x278` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x27C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x290` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A4` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2B8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2BC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2CC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2CD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2CE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2CF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2D0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2D4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2D6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2D8` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2DC` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2E0` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E4` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2EC` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x304` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x308` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x310` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 4 | `unknown5AddedV21` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x318` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x330` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x344` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x35C` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x370` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x388` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x39C` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B4` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C8` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x414` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x418` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x41C` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x420` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x424` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x47C` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x498` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A0` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A4` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4B8` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4BC` | 4 | `rotationFlags` | uint32 | binary | 复合标志，除旋转还包含 XY 速度和继承缩放行为。 |
| `0x4C0` | 4 | `colorSmoothingType` | uint32 | binary | RGB/透明度插值模式。 |
| `0x4C4` | 4 | `sizeSmoothingType` | uint32 | binary | 0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。 |
| `0x4C8` | 4 | `rotationSmoothingType` | uint32 | binary | 旋转插值模式。 |
| `0x4CC` | 20 | `unknown22856fde` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4E0` | 28 | `unknownb35ad6e1` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x4FC` | 36 | `unknown686e5943` | Vector3AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x520` | 28 | `unknown18a90564` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x53C` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x548` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x54C` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x550` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x554` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x55C` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x560` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x564` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x568` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x57C` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x580` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x584` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x598` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x59C` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5A0` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x5AC` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v19 · 1464 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 4 | `additionalFlags` | uint32 | binary | 位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。 |
| `0x00C` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x020` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B4` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0B8` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0BC` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C0` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C4` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0C8` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0CC` | 4 | `sizeHoldTime` | float | binary | 保持区间半宽，区间 m-h 到 m+h。 |
| `0x0D0` | 4 | `colorHoldTime` | float | binary | RGB 保持区间半宽。 |
| `0x0D4` | 4 | `alphaHoldTime` | float | binary | 透明度保持区间半宽。 |
| `0x0D8` | 4 | `rotationHoldTime` | float | binary | 旋转保持区间半宽。 |
| `0x0DC` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x100` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x124` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x160` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x164` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x168` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x16C` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x178` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x17C` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x180` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x184` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x188` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x18C` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x190` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A4` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A8` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1CC` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1F0` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x204` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x218` | 12 | `emissionRegions` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x224` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x228` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x22C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x250` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x254` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x278` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x27C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x290` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A4` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2B8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2BC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2CC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2CD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2CE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2CF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2D0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2D4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2D6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2D8` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2DC` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2E0` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E4` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2EC` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x304` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x308` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x310` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 4 | `unknown5AddedV21` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x318` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x330` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x344` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x35C` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x370` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x388` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x39C` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B4` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C8` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x414` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x418` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x41C` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x420` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x424` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x47C` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x498` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A0` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A4` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4B8` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4BC` | 4 | `rotationFlags` | uint32 | binary | 复合标志，除旋转还包含 XY 速度和继承缩放行为。 |
| `0x4C0` | 4 | `colorSmoothingType` | uint32 | binary | RGB/透明度插值模式。 |
| `0x4C4` | 4 | `sizeSmoothingType` | uint32 | binary | 0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。 |
| `0x4C8` | 4 | `rotationSmoothingType` | uint32 | binary | 旋转插值模式。 |
| `0x4CC` | 20 | `unknown22856fde` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4E0` | 28 | `unknownb35ad6e1` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x4FC` | 36 | `unknown686e5943` | Vector3AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x520` | 28 | `unknown18a90564` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x53C` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x548` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x54C` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x550` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x554` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x55C` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x560` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x564` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x568` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x57C` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x580` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x584` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x598` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x59C` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5A0` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x5AC` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v21 · 1464 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 4 | `additionalFlags` | uint32 | binary | 位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。 |
| `0x00C` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x020` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B4` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0B8` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0BC` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C0` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C4` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0C8` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0CC` | 4 | `sizeHoldTime` | float | binary | 保持区间半宽，区间 m-h 到 m+h。 |
| `0x0D0` | 4 | `colorHoldTime` | float | binary | RGB 保持区间半宽。 |
| `0x0D4` | 4 | `alphaHoldTime` | float | binary | 透明度保持区间半宽。 |
| `0x0D8` | 4 | `rotationHoldTime` | float | binary | 旋转保持区间半宽。 |
| `0x0DC` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x100` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x124` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x160` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x164` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x168` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x16C` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x178` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x17C` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x180` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x184` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x188` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x18C` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x190` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A4` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A8` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1CC` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1F0` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x204` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x218` | 12 | `emissionRegions` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x224` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x228` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x22C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x250` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x254` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x278` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x27C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x290` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A4` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2B8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2BC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2CC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2CD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2CE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2CF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2D0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2D4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2D6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2D8` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2DC` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2E0` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E4` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2EC` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x304` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x308` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x310` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 4 | `unknown5AddedV21` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x318` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x330` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x344` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x35C` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x370` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x388` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x39C` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B4` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C8` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x414` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x418` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x41C` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x420` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x424` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x47C` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x498` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A0` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A4` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4B8` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4BC` | 4 | `rotationFlags` | uint32 | binary | 复合标志，除旋转还包含 XY 速度和继承缩放行为。 |
| `0x4C0` | 4 | `colorSmoothingType` | uint32 | binary | RGB/透明度插值模式。 |
| `0x4C4` | 4 | `sizeSmoothingType` | uint32 | binary | 0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。 |
| `0x4C8` | 4 | `rotationSmoothingType` | uint32 | binary | 旋转插值模式。 |
| `0x4CC` | 20 | `unknown22856fde` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4E0` | 28 | `unknownb35ad6e1` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x4FC` | 36 | `unknown686e5943` | Vector3AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x520` | 28 | `unknown18a90564` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x53C` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x548` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x54C` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x550` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x554` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x55C` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x560` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x564` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x568` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x57C` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x580` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x584` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x598` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x59C` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5A0` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x5AC` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v22 · 1484 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 4 | `additionalFlags` | uint32 | binary | 位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。 |
| `0x00C` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x020` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B4` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0B8` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0BC` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C0` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C4` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0C8` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0CC` | 4 | `sizeHoldTime` | float | binary | 保持区间半宽，区间 m-h 到 m+h。 |
| `0x0D0` | 4 | `colorHoldTime` | float | binary | RGB 保持区间半宽。 |
| `0x0D4` | 4 | `alphaHoldTime` | float | binary | 透明度保持区间半宽。 |
| `0x0D8` | 4 | `rotationHoldTime` | float | binary | 旋转保持区间半宽。 |
| `0x0DC` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x100` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x124` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x160` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x164` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x168` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x16C` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x178` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x17C` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x180` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x184` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x188` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x18C` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x190` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A4` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A8` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1CC` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1F0` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x204` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x218` | 12 | `emissionRegions` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x224` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x228` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x22C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x250` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x254` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x278` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x27C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x290` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A4` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2B8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2BC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2CC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2CD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2CE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2CF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2D0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2D4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2D6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2D8` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2DC` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2E0` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E4` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2EC` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x304` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x308` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x310` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 4 | `unknown5AddedV21` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x318` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x330` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x344` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x35C` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x370` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x388` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x39C` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B4` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C8` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x414` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x418` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x41C` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x420` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x424` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x47C` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x498` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A0` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A4` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4B8` | 8 | `unknown8f507b52` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x4C0` | 4 | `initOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C4` | 4 | `nullOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C8` | 4 | `endOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4CC` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4D0` | 4 | `rotationFlags` | uint32 | binary | 复合标志，除旋转还包含 XY 速度和继承缩放行为。 |
| `0x4D4` | 4 | `colorSmoothingType` | uint32 | binary | RGB/透明度插值模式。 |
| `0x4D8` | 4 | `sizeSmoothingType` | uint32 | binary | 0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。 |
| `0x4DC` | 4 | `rotationSmoothingType` | uint32 | binary | 旋转插值模式。 |
| `0x4E0` | 20 | `unknown22856fde` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4F4` | 28 | `unknownb35ad6e1` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x510` | 36 | `unknown686e5943` | Vector3AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x534` | 28 | `unknown18a90564` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x550` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x55C` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x560` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x564` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x568` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x570` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x574` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x578` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x57C` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x590` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x594` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x598` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x5AC` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5B0` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5B4` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x5C0` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |

## PAR_v23 · 1492 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 4 | `additionalFlags` | uint32 | binary | 位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。 |
| `0x00C` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x020` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B4` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0B8` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0BC` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C0` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C4` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0C8` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0CC` | 4 | `sizeHoldTime` | float | binary | 保持区间半宽，区间 m-h 到 m+h。 |
| `0x0D0` | 4 | `colorHoldTime` | float | binary | RGB 保持区间半宽。 |
| `0x0D4` | 4 | `alphaHoldTime` | float | binary | 透明度保持区间半宽。 |
| `0x0D8` | 4 | `rotationHoldTime` | float | binary | 旋转保持区间半宽。 |
| `0x0DC` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x100` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x124` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x160` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x164` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x168` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x16C` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x178` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x17C` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x180` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x184` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x188` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x18C` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x190` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A4` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1A8` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1CC` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1F0` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x204` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x218` | 12 | `emissionRegions` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x224` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x228` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x22C` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x250` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x254` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x278` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x27C` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x290` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A4` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2B8` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2BC` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2CC` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2CD` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2CE` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2CF` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2D0` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2D4` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2D6` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2D8` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2DC` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2E0` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E4` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2EC` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x300` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x304` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x308` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x310` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 4 | `unknown5AddedV21` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x318` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x330` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x344` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x35C` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x370` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x388` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x39C` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B4` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3C8` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E0` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3F4` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x400` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x414` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x418` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x41C` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x420` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x424` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x438` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x44C` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x458` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x46C` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x47C` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x484` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x498` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A0` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A4` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4B8` | 8 | `unknown8f507b52` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x4C0` | 4 | `initOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C4` | 4 | `nullOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C8` | 4 | `endOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4CC` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4D0` | 4 | `rotationFlags` | uint32 | binary | 复合标志，除旋转还包含 XY 速度和继承缩放行为。 |
| `0x4D4` | 4 | `colorSmoothingType` | uint32 | binary | RGB/透明度插值模式。 |
| `0x4D8` | 4 | `sizeSmoothingType` | uint32 | binary | 0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。 |
| `0x4DC` | 4 | `rotationSmoothingType` | uint32 | binary | 旋转插值模式。 |
| `0x4E0` | 20 | `unknown22856fde` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4F4` | 28 | `unknownb35ad6e1` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x510` | 36 | `unknown686e5943` | Vector3AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x534` | 28 | `unknown18a90564` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x550` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x55C` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x560` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x564` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x568` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x570` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x574` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x578` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x57C` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x590` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x594` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x598` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x5AC` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5B0` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5B4` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x5C0` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |
| `0x5CC` | 4 | `unknown9a7afdf2` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5D0` | 4 | `unknown87d57a7a` | bytes | unverified | 尚未逐字段验证运行语义。 |

## PAR_v24 · 1496 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `boneIndex` | uint32 | binary | 关联骨骼；发射器变换来源。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | binary | 索引 MATM，不是直接索引 MAT_。 |
| `0x008` | 4 | `additionalFlags` | uint32 | binary | 位 1/2/4：速度/寿命/质量随机；位 8：世界空间。旧 trailingEnabled 命名有误。 |
| `0x00C` | 20 | `emissionSpeed1` | FloatAnimationReference | binary | 固定速度或随机区间端点。 |
| `0x020` | 20 | `emissionSpeed2` | FloatAnimationReference | binary | 随机初速度另一端。 |
| `0x034` | 20 | `emissionAngleX` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x048` | 20 | `emissionAngleY` | FloatAnimationReference | binary | 方向角；生成代码执行角度到弧度转换。 |
| `0x05C` | 20 | `emissionSpreadX` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x070` | 20 | `emissionSpreadY` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x084` | 20 | `lifespan1` | FloatAnimationReference | binary | 固定寿命或随机区间端点；生成时确定。 |
| `0x098` | 20 | `lifespan2` | FloatAnimationReference | binary | 随机寿命另一端。 |
| `0x0AC` | 4 | `killSphere` | float | schema | 尚未逐字段验证运行语义。 |
| `0x0B0` | 4 | `unknownf21cc980` | bytes | binary | 已识别为 X 加速度 float。 |
| `0x0B4` | 4 | `unknown54b2bb52` | bytes | binary | 已识别为 Y 加速度 float。 |
| `0x0B8` | 4 | `zAcceleration` | float | binary | Z 加速度，与 X/Y 一起参与运动。 |
| `0x0BC` | 4 | `sizeAnimationMiddle` | float | binary | 尺寸中间时刻，归一化寿命。 |
| `0x0C0` | 4 | `colorAnimationMiddle` | float | binary | RGB 中间时刻。 |
| `0x0C4` | 4 | `alphaAnimationMiddle` | float | binary | 透明度中间时刻。 |
| `0x0C8` | 4 | `rotationAnimationMiddle` | float | binary | 旋转中间时刻。 |
| `0x0CC` | 4 | `sizeHoldTime` | float | binary | 保持区间半宽，区间 m-h 到 m+h。 |
| `0x0D0` | 4 | `colorHoldTime` | float | binary | RGB 保持区间半宽。 |
| `0x0D4` | 4 | `alphaHoldTime` | float | binary | 透明度保持区间半宽。 |
| `0x0D8` | 4 | `rotationHoldTime` | float | binary | 旋转保持区间半宽。 |
| `0x0DC` | 36 | `particleSizes1` | Vector3AnimationReferenceV0 | binary | 初始、中间、结束三个尺寸，不是 XYZ 轴尺寸。 |
| `0x100` | 36 | `rotationValues1` | Vector3AnimationReferenceV0 | binary | 三个寿命阶段的旋转值。 |
| `0x124` | 20 | `initialColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x138` | 20 | `middleColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x14C` | 20 | `finalColor1` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x160` | 4 | `drag` | float | binary | CPU 阻力系数；乘质量倒数，并限制单步耗散。 |
| `0x164` | 4 | `mass` | float | binary | 质量；运行时存倒数。 |
| `0x168` | 4 | `mass2` | float | binary | 随机质量另一端。 |
| `0x16C` | 4 | `unknownFloat2c` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x174` | 2 | `forceChannelsFillerBytes` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 尚未逐字段验证运行语义。 |
| `0x178` | 4 | `unknownc851d80` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x17C` | 4 | `noiseAmplitude` | float | binary | 噪声位移幅度；噪声函数尚未完整恢复。 |
| `0x180` | 4 | `noiseFrequency` | float | binary | 采样时间坐标使用 age × frequency。 |
| `0x184` | 4 | `noiseCohesion` | float | binary | 参与采样坐标 t × cohesion + 随机相位。 |
| `0x188` | 4 | `noiseEdge` | float | binary | 出生初期幅度乘 t/edge，直到 t >= edge。 |
| `0x18C` | 4 | `indexPlusHighestIndex` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x190` | 4 | `maxParticles` | uint32 | binary | 容量上限还受客户端缓冲预算限制。 |
| `0x194` | 20 | `emissionRate` | FloatAnimationReference | binary | 连续发射率；先按动画时间求值，发射量保留小数余量。 |
| `0x1A8` | 4 | `emissionAreaType` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x1AC` | 36 | `emissionAreaSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1D0` | 36 | `emissionAreaCutoutSize` | Vector3AnimationReferenceV0 | schema | 尚未逐字段验证运行语义。 |
| `0x1F4` | 20 | `emissionAreaRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x208` | 20 | `emissionAreaCutoutRadius` | FloatAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x21C` | 12 | `emissionRegions` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x228` | 4 | `emissionType` | uint32 | binary | 初速度方向生成模式。 |
| `0x22C` | 4 | `randomizeWithParticleSizes2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x230` | 36 | `particleSizes2` | Vector3AnimationReferenceV0 | binary | 随机尺寸另一条三阶段曲线。 |
| `0x254` | 4 | `randomizeWithRotationValues2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x258` | 36 | `rotationValues2` | Vector3AnimationReferenceV0 | binary | 随机旋转另一组值。 |
| `0x27C` | 4 | `randomizeWithColor2` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x280` | 20 | `initialColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x294` | 20 | `middleColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2A8` | 20 | `finalColor2` | ColorAnimationReference | schema | 尚未逐字段验证运行语义。 |
| `0x2BC` | 4 | `unknown7` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2C0` | 16 | `partEmit` | Int16AnimationReference | binary | 爆发数量；需处理时间步跨越的动画关键帧。 |
| `0x2D0` | 1 | `phase1StartImageIndex` | uint8 | binary | 第一阶段起始帧。 |
| `0x2D1` | 1 | `phase1EndImageIndex` | uint8 | binary | 第一阶段结束帧。 |
| `0x2D2` | 1 | `phase2EndImageIndex` | uint8 | binary | 第二阶段结束帧。 |
| `0x2D3` | 1 | `phase2StartImageIndex` | uint8 | schema | 尚未逐字段验证运行语义。 |
| `0x2D4` | 4 | `relativePhase1Length` | float | binary | 第一阶段比例；精确边界待 shader 核对。 |
| `0x2D8` | 2 | `numberOfColumns` | uint16 | binary | 图集列数。 |
| `0x2DA` | 2 | `numberOfRows` | uint16 | binary | 图集行数。 |
| `0x2DC` | 4 | `columnWidth` | float | binary | 单列 UV 宽度。 |
| `0x2E0` | 4 | `rowHeight` | float | binary | 单行 UV 高度。 |
| `0x2E4` | 4 | `bounce` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2E8` | 4 | `friction` | float | schema | 尚未逐字段验证运行语义。 |
| `0x2EC` | 4 | `unknown9` | int32 | unverified | 尚未逐字段验证运行语义。 |
| `0x2F0` | 20 | `unknown700df5cf` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x304` | 4 | `particleType` | uint32 | binary | 决定几何类型，特殊枚举不能一律当普通 billboard。 |
| `0x308` | 4 | `lengthWidthRatio` | float | binary | 类型相关参数，参与速度拉伸和尾长限制。 |
| `0x30C` | 8 | `unknown11` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x314` | 4 | `unknownFloat7` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x318` | 4 | `unknown5AddedV21` | float | unverified | 尚未逐字段验证运行语义。 |
| `0x31C` | 4 | `unknown9ffad0f0` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x320` | 20 | `unknowne0bd54c8` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x334` | 20 | `unknowna2d44d80` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x348` | 4 | `unknownb6d53a88` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x34C` | 20 | `unknownf8e2b3d0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x360` | 20 | `unknown54f4ae30` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x374` | 4 | `unknownf8b3d529` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x378` | 20 | `unknown5f54fb02` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x38C` | 20 | `unknown84d843d6` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3A0` | 4 | `unknown6b3b9f9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3A4` | 20 | `unknown9cb3dd18` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3B8` | 20 | `unknown2e01be90` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3CC` | 4 | `unknowneff4c5be` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x3D0` | 20 | `unknownf6193fc0` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3E4` | 20 | `unknowna5e2260a` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x3F8` | 4 | `unknown9aa3bbb9` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x3FC` | 8 | `unknown485f7eea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x404` | 4 | `initOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x408` | 4 | `nullOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x40C` | 4 | `endOfUnknown485f7eea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x410` | 8 | `unknown34b6f141` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x418` | 4 | `initOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x41C` | 4 | `nullOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x420` | 4 | `endOfUnknown34b6f141` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x424` | 4 | `unknownb69653a4` | uint32 | unverified | 尚未逐字段验证运行语义。 |
| `0x428` | 20 | `unknown89cdf966` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x43C` | 20 | `unknown4eefdfc1` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x450` | 4 | `unknownb47e5f82` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x454` | 8 | `unknownab37a1d5` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x45C` | 4 | `initOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x460` | 4 | `nullOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x464` | 4 | `endOfUnknownab37a1d5` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x468` | 8 | `unknownbef7f4d3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x470` | 4 | `initOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x474` | 4 | `nullOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x478` | 4 | `endOfUnknownbef7f4d3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x47C` | 4 | `unknown8262f69c` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x480` | 8 | `unknownb2dbf2f3` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x488` | 4 | `initOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x48C` | 4 | `nullOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x490` | 4 | `endOfUnknownb2dbf2f3` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x494` | 8 | `unknown3c76d64c` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x49C` | 4 | `initOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A0` | 4 | `nullOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A4` | 4 | `endOfUnknown3c76d64c` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4A8` | 20 | `unknownbc151e17` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4BC` | 8 | `unknown8f507b52` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x4C4` | 4 | `initOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4C8` | 4 | `nullOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4CC` | 4 | `endOfUnknown8f507b52` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x4D0` | 4 | `flags` | uint32 | binary | 功能标志；位名并非全部已经验证。 |
| `0x4D4` | 4 | `rotationFlags` | uint32 | binary | 复合标志，除旋转还包含 XY 速度和继承缩放行为。 |
| `0x4D8` | 4 | `colorSmoothingType` | uint32 | binary | RGB/透明度插值模式。 |
| `0x4DC` | 4 | `sizeSmoothingType` | uint32 | binary | 0线性/1Smoothstep/2Bezier/3线性保持/4Bezier保持。 |
| `0x4E0` | 4 | `rotationSmoothingType` | uint32 | binary | 旋转插值模式。 |
| `0x4E4` | 20 | `unknown22856fde` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x4F8` | 28 | `unknownb35ad6e1` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x514` | 36 | `unknown686e5943` | Vector3AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x538` | 28 | `unknown18a90564` | Vector2AnimationReferenceV0 | unverified | 尚未逐字段验证运行语义。 |
| `0x554` | 12 | `spawnPoints` | Reference | schema | 尚未逐字段验证运行语义。 |
| `0x560` | 4 | `windMultiplier` | float | binary | CPU 路径缩放场景风速，叠加到位移速度。 |
| `0x564` | 4 | `lodReduce` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x568` | 4 | `lodCut` | uint32 | schema | 尚未逐字段验证运行语义。 |
| `0x56C` | 8 | `unknown21ca0cea` | AnimationReferenceHeader | unverified | 尚未逐字段验证运行语义。 |
| `0x574` | 4 | `initOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x578` | 4 | `nullOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x57C` | 4 | `endOfUnknown21ca0cea` | bytes | schema | 尚未逐字段验证运行语义。 |
| `0x580` | 20 | `unknown1e97145f` | FloatAnimationReference | unverified | 尚未逐字段验证运行语义。 |
| `0x594` | 4 | `trailingParticlesIndex` | int32 | binary | 子粒子系统索引。 |
| `0x598` | 4 | `trailingParticlesChance` | float | binary | 生成概率。 |
| `0x59C` | 20 | `trailingParticlesRate` | FloatAnimationReference | binary | 子粒子持续发射率；不等同于拉伸 billboard。 |
| `0x5B0` | 4 | `unknownfdab7ff3` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5B4` | 4 | `unknown7d4a9e6b` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5B8` | 12 | `usedModel` | Reference | binary | 模型粒子的模型路径引用。 |
| `0x5C4` | 12 | `copyIndices` | Reference | binary | 关联 PARC 发射器副本。 |
| `0x5D0` | 4 | `unknown9a7afdf2` | bytes | unverified | 尚未逐字段验证运行语义。 |
| `0x5D4` | 4 | `unknown87d57a7a` | bytes | unverified | 尚未逐字段验证运行语义。 |

## PARCv0 · 40 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 20 | `emissionRate` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x014` | 16 | `partEmit` | Int16AnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x024` | 4 | `boneIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |

## RIB_v4 · 744 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 2 | `boneIndex` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x002` | 2 | `unknown13c070e5` | uint16 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x008` | 20 | `speed` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x01C` | 20 | `unknown75e0b576` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x030` | 4 | `unknownd30655aa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x034` | 20 | `pitch` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x048` | 20 | `yaw` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x05C` | 20 | `unknownee00ae0a` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x070` | 20 | `unknown1686c0b7` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x084` | 20 | `lifespan` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x098` | 20 | `unknown9eba8df8` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0AC` | 4 | `unknown26271cbe` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B0` | 4 | `unknownda0542fa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B4` | 4 | `unknown76f48851` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B8` | 4 | `unknown874bdc23` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0BC` | 4 | `gravity` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C0` | 4 | `sizeMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C4` | 4 | `colorMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C8` | 4 | `alphaMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0CC` | 4 | `rotationMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D0` | 36 | `size` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0F4` | 36 | `rotation` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x118` | 20 | `baseColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x12C` | 20 | `centerColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x140` | 20 | `tipColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x154` | 4 | `drag` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x158` | 4 | `massProbablyUnused` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x15C` | 4 | `mass` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x160` | 4 | `unknownc7004d01` | float | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x164` | 4 | `unknown20683e1b` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x168` | 4 | `worldSpace` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16C` | 2 | `localForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16E` | 2 | `worldForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x170` | 2 | `localForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x172` | 2 | `worldForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x174` | 4 | `surfaceNoiseAmplitude` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x178` | 4 | `surfaceNoiseNumberOfWaves` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x17C` | 4 | `surfaceNoiseFrequency` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x180` | 4 | `surfaceNoiseScale` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x184` | 4 | `ribbonType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x188` | 4 | `cullType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x18C` | 4 | `ribbonDivisions` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x190` | 4 | `ribbonSides` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x194` | 4 | `starRatio` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x198` | 20 | `length` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1AC` | 4 | `unknown3fbae7d6` | int32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1B0` | 12 | `endPoints` | Reference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1BC` | 20 | `active` | UInt32AnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D0` | 4 | `flags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D4` | 4 | `sizeSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D8` | 4 | `colorSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1DC` | 4 | `lodReduce` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E0` | 4 | `lodCut` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E4` | 4 | `pitchVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E8` | 20 | `pitchVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1FC` | 20 | `pitchVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x210` | 4 | `yawVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x214` | 20 | `yawVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x228` | 20 | `yawVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x23C` | 4 | `speedVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x240` | 20 | `speedVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x254` | 20 | `speedVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x268` | 4 | `sizeVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x26C` | 20 | `sizeVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x280` | 20 | `sizeVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x294` | 4 | `alphaVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x298` | 20 | `alphaVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2AC` | 20 | `alphaVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2C0` | 20 | `parentVelocity` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2D4` | 20 | `overlayPhase` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |

## RIB_v5 · 748 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 2 | `boneIndex` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x002` | 2 | `unknown13c070e5` | uint16 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x008` | 20 | `speed` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x01C` | 20 | `unknown75e0b576` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x030` | 4 | `unknownd30655aa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x034` | 20 | `pitch` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x048` | 20 | `yaw` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x05C` | 20 | `unknownee00ae0a` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x070` | 20 | `unknown1686c0b7` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x084` | 20 | `lifespan` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x098` | 20 | `unknown9eba8df8` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0AC` | 4 | `unknown26271cbe` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B0` | 4 | `unknownda0542fa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B4` | 4 | `unknown76f48851` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B8` | 4 | `unknown874bdc23` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0BC` | 4 | `gravity` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C0` | 4 | `sizeMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C4` | 4 | `colorMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C8` | 4 | `alphaMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0CC` | 4 | `rotationMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D0` | 36 | `size` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0F4` | 36 | `rotation` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x118` | 20 | `baseColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x12C` | 20 | `centerColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x140` | 20 | `tipColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x154` | 4 | `drag` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x158` | 4 | `massProbablyUnused` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x15C` | 4 | `mass` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x160` | 4 | `unknownc7004d01` | float | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x164` | 4 | `unknown20683e1b` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x168` | 4 | `worldSpace` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16C` | 2 | `localForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16E` | 2 | `worldForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x170` | 2 | `localForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x172` | 2 | `worldForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x174` | 4 | `surfaceNoiseAmplitude` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x178` | 4 | `surfaceNoiseNumberOfWaves` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x17C` | 4 | `surfaceNoiseFrequency` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x180` | 4 | `surfaceNoiseScale` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x184` | 4 | `indexPlusHighestIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x188` | 4 | `ribbonType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x18C` | 4 | `cullType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x190` | 4 | `ribbonDivisions` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x194` | 4 | `ribbonSides` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x198` | 4 | `starRatio` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x19C` | 20 | `length` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1B0` | 4 | `unknown3fbae7d6` | int32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1B4` | 12 | `endPoints` | Reference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1C0` | 20 | `active` | UInt32AnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D4` | 4 | `flags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D8` | 4 | `sizeSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1DC` | 4 | `colorSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E0` | 4 | `lodReduce` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E4` | 4 | `lodCut` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E8` | 4 | `pitchVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1EC` | 20 | `pitchVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x200` | 20 | `pitchVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x214` | 4 | `yawVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x218` | 20 | `yawVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x22C` | 20 | `yawVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x240` | 4 | `speedVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x244` | 20 | `speedVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x258` | 20 | `speedVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x26C` | 4 | `sizeVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x270` | 20 | `sizeVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x284` | 20 | `sizeVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x298` | 4 | `alphaVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x29C` | 20 | `alphaVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2B0` | 20 | `alphaVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2C4` | 20 | `parentVelocity` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2D8` | 20 | `overlayPhase` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |

## RIB_v6 · 748 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 2 | `boneIndex` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x002` | 2 | `unknown13c070e5` | uint16 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x008` | 20 | `speed` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x01C` | 20 | `unknown75e0b576` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x030` | 4 | `unknownd30655aa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x034` | 20 | `pitch` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x048` | 20 | `yaw` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x05C` | 20 | `unknownee00ae0a` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x070` | 20 | `unknown1686c0b7` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x084` | 20 | `lifespan` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x098` | 20 | `unknown9eba8df8` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0AC` | 4 | `unknown26271cbe` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B0` | 4 | `unknownda0542fa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B4` | 4 | `unknown76f48851` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B8` | 4 | `unknown874bdc23` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0BC` | 4 | `gravity` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C0` | 4 | `sizeMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C4` | 4 | `colorMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C8` | 4 | `alphaMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0CC` | 4 | `rotationMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D0` | 36 | `size` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0F4` | 36 | `rotation` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x118` | 20 | `baseColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x12C` | 20 | `centerColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x140` | 20 | `tipColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x154` | 4 | `drag` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x158` | 4 | `massProbablyUnused` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x15C` | 4 | `mass` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x160` | 4 | `unknownc7004d01` | float | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x164` | 4 | `unknown20683e1b` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x168` | 4 | `worldSpace` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16C` | 2 | `localForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16E` | 2 | `worldForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x170` | 2 | `localForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x172` | 2 | `worldForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x174` | 4 | `surfaceNoiseAmplitude` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x178` | 4 | `surfaceNoiseNumberOfWaves` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x17C` | 4 | `surfaceNoiseFrequency` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x180` | 4 | `surfaceNoiseScale` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x184` | 4 | `indexPlusHighestIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x188` | 4 | `ribbonType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x18C` | 4 | `cullType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x190` | 4 | `ribbonDivisions` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x194` | 4 | `ribbonSides` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x198` | 4 | `starRatio` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x19C` | 20 | `length` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1B0` | 4 | `unknown3fbae7d6` | int32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1B4` | 12 | `endPoints` | Reference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1C0` | 20 | `active` | UInt32AnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D4` | 4 | `flags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D8` | 4 | `sizeSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1DC` | 4 | `colorSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E0` | 4 | `lodReduce` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E4` | 4 | `lodCut` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E8` | 4 | `pitchVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1EC` | 20 | `pitchVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x200` | 20 | `pitchVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x214` | 4 | `yawVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x218` | 20 | `yawVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x22C` | 20 | `yawVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x240` | 4 | `speedVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x244` | 20 | `speedVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x258` | 20 | `speedVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x26C` | 4 | `sizeVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x270` | 20 | `sizeVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x284` | 20 | `sizeVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x298` | 4 | `alphaVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x29C` | 20 | `alphaVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2B0` | 20 | `alphaVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2C4` | 20 | `parentVelocity` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2D8` | 20 | `overlayPhase` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |

## RIB_v8 · 756 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 2 | `boneIndex` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x002` | 2 | `unknown13c070e5` | uint16 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x008` | 4 | `additionalFlags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x00C` | 20 | `speed` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x020` | 20 | `unknown75e0b576` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x034` | 20 | `yaw` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x048` | 20 | `pitch` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x05C` | 20 | `unknownee00ae0a` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x070` | 20 | `unknown1686c0b7` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x084` | 20 | `lifespan` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x098` | 20 | `unknown9eba8df8` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0AC` | 4 | `unknown26271cbe` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B0` | 4 | `unknownda0542fa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B4` | 4 | `unknown76f48851` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B8` | 4 | `gravity` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0BC` | 4 | `sizeMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C0` | 4 | `colorMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C4` | 4 | `alphaMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C8` | 4 | `rotationMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0CC` | 4 | `sizeMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D0` | 4 | `colorMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D4` | 4 | `alphaMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D8` | 4 | `rotationMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0DC` | 36 | `size` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x100` | 36 | `rotation` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x124` | 20 | `baseColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x138` | 20 | `centerColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x14C` | 20 | `tipColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x160` | 4 | `drag` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x164` | 4 | `mass` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x168` | 4 | `massProbablyUnused` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16C` | 4 | `unknownc7004d01` | float | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x174` | 2 | `localForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x178` | 4 | `surfaceNoiseAmplitude` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x17C` | 4 | `surfaceNoiseNumberOfWaves` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x180` | 4 | `surfaceNoiseFrequency` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x184` | 4 | `surfaceNoiseScale` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x188` | 4 | `indexPlusHighestIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x18C` | 4 | `ribbonType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x190` | 4 | `cullType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x194` | 4 | `ribbonDivisions` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x198` | 4 | `ribbonSides` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x19C` | 4 | `starRatio` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1A0` | 20 | `length` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1B4` | 12 | `endPoints` | Reference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1C0` | 20 | `active` | UInt32AnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D4` | 4 | `flags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D8` | 4 | `sizeSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1DC` | 4 | `colorSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E0` | 4 | `friction` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E4` | 4 | `bounce` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E8` | 4 | `lodReduce` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1EC` | 4 | `lodCut` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1F0` | 4 | `yawVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1F4` | 20 | `yawVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x208` | 20 | `yawVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x21C` | 4 | `pitchVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x220` | 20 | `pitchVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x234` | 20 | `pitchVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x248` | 4 | `speedVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x24C` | 20 | `speedVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x260` | 20 | `speedVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x274` | 4 | `sizeVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x278` | 20 | `sizeVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x28C` | 20 | `sizeVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2A0` | 4 | `alphaVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2A4` | 20 | `alphaVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2B8` | 20 | `alphaVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2CC` | 20 | `parentVelocity` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2E0` | 20 | `overlayPhase` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |

## RIB_v9 · 760 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 2 | `boneIndex` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x002` | 2 | `unknown13c070e5` | uint16 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x004` | 4 | `materialReferenceIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x008` | 4 | `additionalFlags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x00C` | 20 | `speed` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x020` | 20 | `unknown75e0b576` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x034` | 20 | `yaw` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x048` | 20 | `pitch` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x05C` | 20 | `unknownee00ae0a` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x070` | 20 | `unknown1686c0b7` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x084` | 20 | `lifespan` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x098` | 20 | `unknown9eba8df8` | FloatAnimationReference | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0AC` | 4 | `unknown26271cbe` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B0` | 4 | `unknownda0542fa` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B4` | 4 | `unknown76f48851` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0B8` | 4 | `gravity` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0BC` | 4 | `sizeMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C0` | 4 | `colorMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C4` | 4 | `alphaMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0C8` | 4 | `rotationMiddleTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0CC` | 4 | `sizeMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D0` | 4 | `colorMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D4` | 4 | `alphaMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0D8` | 4 | `rotationMiddleHoldTime` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x0DC` | 36 | `size` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x100` | 36 | `rotation` | Vector3AnimationReferenceV0 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x124` | 20 | `baseColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x138` | 20 | `centerColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x14C` | 20 | `tipColoring` | ColorAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x160` | 4 | `drag` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x164` | 4 | `mass` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x168` | 4 | `massProbablyUnused` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x16C` | 4 | `unknownc7004d01` | float | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x170` | 2 | `localForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x172` | 2 | `worldForceChannels` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x174` | 2 | `localForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x176` | 2 | `worldForceChannelsCopy` | uint16 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x178` | 4 | `unknownfb168d8c` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x17C` | 4 | `surfaceNoiseAmplitude` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x180` | 4 | `surfaceNoiseNumberOfWaves` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x184` | 4 | `surfaceNoiseFrequency` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x188` | 4 | `surfaceNoiseScale` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x18C` | 4 | `indexPlusHighestIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x190` | 4 | `ribbonType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x194` | 4 | `cullType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x198` | 4 | `ribbonDivisions` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x19C` | 4 | `ribbonSides` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1A0` | 4 | `starRatio` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1A4` | 20 | `length` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1B8` | 12 | `endPoints` | Reference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1C4` | 20 | `active` | UInt32AnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1D8` | 4 | `flags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1DC` | 4 | `sizeSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E0` | 4 | `colorSmoothing` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E4` | 4 | `friction` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1E8` | 4 | `bounce` | float | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1EC` | 4 | `lodReduce` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1F0` | 4 | `lodCut` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1F4` | 4 | `yawVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x1F8` | 20 | `yawVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x20C` | 20 | `yawVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x220` | 4 | `pitchVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x224` | 20 | `pitchVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x238` | 20 | `pitchVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x24C` | 4 | `speedVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x250` | 20 | `speedVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x264` | 20 | `speedVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x278` | 4 | `sizeVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x27C` | 20 | `sizeVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x290` | 20 | `sizeVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2A4` | 4 | `alphaVariationType` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2A8` | 20 | `alphaVariationAmplitude` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2BC` | 20 | `alphaVariationFrequency` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2D0` | 20 | `parentVelocity` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x2E4` | 20 | `overlayPhase` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |

## FOR_v1 · 104 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `type` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x004` | 4 | `shape` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x008` | 4 | `unknown1` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x00C` | 4 | `boneIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x010` | 4 | `flags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x014` | 4 | `channels` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x018` | 20 | `strength` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x02C` | 20 | `width` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x040` | 20 | `height` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x054` | 20 | `length` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |

## FOR_v2 · 104 字节

| 偏移 | 长度 | 字段 | 类型 | 语义证据 | 说明 |
|---:|---:|---|---|---|---|
| `0x000` | 4 | `type` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x004` | 4 | `shape` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x008` | 4 | `unknown1` | uint32 | unverified | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x00C` | 4 | `boneIndex` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x010` | 4 | `flags` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x014` | 4 | `channels` | uint32 | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x018` | 20 | `strength` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x02C` | 20 | `width` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x040` | 20 | `height` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
| `0x054` | 20 | `length` | FloatAnimationReference | schema | 第三方结构定义，尚未逐字段追踪客户端。 |
