# 粒子 Flipbook UV 不叠加普通 LAYR 变换

## 方框截断的原因

`aiur_voidtendril_voidzone_missile_impact.m3` 的 PAR[3] 使用标准材质 `222ww`，发光层贴图是 `Shockwave1_Burn1RingPurple.dds`，`uvSource=6`，`uvTiling=(0.85,0.85)`，粒子图集为 1×1。

旧查看器对全部贴图层应用普通的 UV 矩阵，把该圆环贴图采样范围缩到 `[0.075,0.925]`。效果相当于放大贴图约 1/0.85 倍，圆环超出粒子四边形，露出四条直线截边。隔离 PAR[3] 后仍出现此现象，排除了其他发射器遮盖。

## 官方依据

二进制：SC2Editor 5.0.15.96516，ImageBase `0x140000000`；SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。地址均为 RVA。

- [`1c0d780`](../reverse/evidence/materials-current/decompiled/1c0d780.c)：判断 LAYR 偏移、旋转、缩放引用需要提交后，把 `LAYR+0x28`（uvSource）作为第七参数传给 `1c10db0`。LAYR 自身的图集帧使用另一条注册路径。
- [`1c10db0`](../reverse/evidence/particle-uv-001/decompiled/1c10db0.c)：只有 `param_7 != 6` 才分配并注册普通 UV 变换。汇编 `1c10dcc: CMP EDI,6`、`1c10dcf: JZ 1c10eea` 在分配之前直接返回。
- [`particle.fx`](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/particle.fx)：`EmitParticleUV` 在 `UVMAP_PARTICLE_FLIPBOOK` 分支生成粒子图集坐标；枚举 6 来自 `materialdefines.fx`。
- [`pscommon.fx`](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/pscommon.fx)：`GetUVEmitter` 通过变换开关决定返回原坐标还是矩阵乘后的坐标，普通矩阵不是无条件应用。

## 修正与验证

`web/materials.js` 对 `uvSource=6` 提交恒等的普通 UV 矩阵，保留粒子图集坐标；其他 UV 来源继续使用现有变换。未修改 M3、DDS、粒子几何尺寸或强加圆形裁剪。

`reverse/verify_particle_uv.py` 对 12 种 uvSource 执行原始函数入口机器码。source=6 直接返回，其余在到达分配调用时截停。报告位于 `particle-uv-001/registration-oracle.json`，仅验证入口控制流，不声称运行了完整引擎。

`tests/particle_uv_view.py` 在真实 Qt WebGL 中验证：source=6 的圆环不受普通 offset/angle/tiling 改动影响；source=0 仍受这些参数影响；粒子图集分格仍生效，并保存整个爆炸效果在 0.36 秒的截图。支持 `--packaged`。

这次只修复 Flipbook 叠加普通变换的问题。世界平面 UV、type 9 粒子、环境层、碰撞及 HDR 等已知差异仍未在此轮实现。
