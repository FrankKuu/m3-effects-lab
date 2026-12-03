# 旧版粒子开关与地面速度定向粒子

对象：参考库“棕色能量环绕粒子” `razorplague.m3`，包含 8 个 PAR_ v12 发射器。

## 已确认的问题

旧预览器只读取新版 `additionalFlags`。v12 将随机速度、随机寿命、随机质量和
世界空间运动分别存储为四个 uint32，因此旧文件的这些开关全部丢失。
原始 M3 并没有缺少相应设置。

`app/m3file.py` 在检查报告中提供转换后的 additionalFlags，并保留原字段、
`_version/_offset/_block` 与 sourceVersion。不改写 M3 文件；v17 及以后的位标志不变。

| 旧字段非零 | 新 additionalFlags 位 |
| --- | --- |
| randomizeWithEmissionSpeed2 | 0x1 |
| randomizeWithLifespan2 | 0x2 |
| randomizeWithMass2 | 0x4 |
| trailingEnabled | 0x8 |

该模型转换结果为 `[3,11,11,11,11,8,11,11]`：第 0 组在本地空间运动，
其余组出生后保留世界位置，不随模型后续移动整体平移。

第 4 组使用 particleType=6。旧预览器落入普通 billboard 分支；现按官方
`PARTICLE_TERRAIN_DIR_ORIENTED` 路径生成平面几何：速度投影到地面法线的垂直平面，
宽轴为投影方向与法线的叉积，长轴乘 `max(ratio, speed*ratio)`。
这个类型不使用作者旋转曲线来旋转卡片。

CPU 将 lengthWidthRatio 乘 32，截断为 signed int16，存入 rotation.x；shader 再除以 32。
因此模型里的 0.4 实际送入 shader 是 0.375，不能直接使用 0.4。
速度平方小于 float32(0.001) 时，上传器采用保存的停止方向。
初速度平方小于 float32(0.00001) 的类型 6 粒子由原始出生路径标记死亡。

## 官方证据和测试

二进制 SC2Editor_x64.exe build 96516，SHA256：
`52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。

- `1cc2870`：旧 PAR 转换。`reverse/verify_legacy_particles.py` 执行完整原始转换函数，
  仅替代 CRT memset；8 个真实记录及 16 种开关组合全部通过。共同字段也逐项记录差异，
  该模型没有其他共同字段被转换器改变。
- `1c929e0`：CPU 粒子顶点上传。`reverse/verify_terrain_direction.py` 执行完整原始函数，
  不替代任何被调函数；使用单个排序实例、无场景的平面法线回退，覆盖 24 个速度／比例输入。
- `1bd93e0`：出生速度、初始保存方向、近零速度死亡；`1c96670`：首次接近停止时保存前一速度方向。
- `reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/particle.fx`：
  rotation 解包及 type 6 几何公式。
- `tests/test_legacy_particles.py` 对照原始转换输出，并检查新版标志和原始定位信息不被改变。
- `tests/particle-geometry.test.cjs` 对照原始上传器输出，检查投影、长度和近零速度回退。
- `tests/razorplague_view.py`：真实 Qt WebGL 加载；检查随机寿命范围、世界／本地空间、
  地面粒子不随相机转动、长度公式、模型平移、确定性重播、播放及 Stand/Death/Birth。
  `--packaged` 使用打包前端；`tests/render_smoke.py` 另以实际 EXE 验证内嵌解析器。
- `tests/razorplague_layers.py` 仅在测试服务中隔离材质和粒子，用于确认画面来源，
  不改写模型。两组交叉细线来自 PAR 2/3，环状光纹来自网格，不能把它们当成同一层调整。

## 范围

地面方向使用平面法线 `(0,0,1)`，尚不采样实际地图地形。
此修复不覆盖发射区 cutout、非单位骨骼缩放下的全部力场缓存行为、游戏随机种子和 LOD。
两种官方函数的指令级测试不等于完整游戏画面验收；截图的动画时间、相机及场景设置仍需对齐。
