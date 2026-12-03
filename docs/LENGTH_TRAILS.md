# 按长度裁剪的导弹尾焰

修订 `official-length-trails-20261001`。案例为参考库“红色尾焰长导弹”，`Assets/effects/terran/ordnancetowermissile/ordinancetowermissile.m3`。

## 根因

RIB0：billboard，cullType=1，length=1.5，speed=3，lifespan=1。此前实现仍按寿命删节点，实际画出约3单位的尾焰，并沿用反向 `1-age` UV。第二自发光层 FireTile7Alpha.dds 以乘法调制第一层 FireTile7.dds；该贴图顶部近白、底部接近黑。反向采样把最老的尾端画成纯白硬边。

当前混合 GPU 的长度裁剪路径沿中心线累计距离，插值出最大长度边界，同时插值边界出生时间；颜色、宽度和纵向UV共同使用归一化年龄。完整尾焰的头部V=0、尾部V=1。没有修改贴图、M3、自发光倍数或混合模式。

## 官方依据

SC2Editor_x64.exe 96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`，地址为RVA。

- `1db1320`：本模型选择 simulation=2。无端点、无强制CPU、无力场、无噪声，且 cullType非0。
- `1be2100`：cullType=1 时节点的结束时间取出生时间+1，不使用普通 lifespan。这为 shader 的年龄标量提供单位时间基准。
- `1c9ca30`：节点位置经 `1c9b310` 求值后，从发射器开始沿链累计距离，以 `length * 当前发射器最大轴缩放` 为边界。越过边界时线性插值位置与出生时间，保存 lockedTailPosition/time；`ageScale=1/(systemTime-tailBirthTime)`。后续更老节点被回收，保留跨界节点。
- 尚未达到最大长度时，ageScale使用 `累计长度/最大长度/(最旧出生时间与最新出生时间之差的绝对值)`，不把完整渐变强行铺满短尾焰。
- `1c5a410` 将 ageScale 上传到 p_vGPURibbonValues.w。`ribbon.fx` 的 clampTail 分支用它归一化年龄、夹住尾端；普通UV为 `1-(-age+1)=age`。宽度和颜色插值使用同一年龄。

证据：`reverse/evidence/ribbon-003/decompiled/{1be2100,1c9ca30,1c5a410}.c`、官方 `ribbon.fx`。`reverse/verify_length_trail.py` 直接执行 `1c9cd1e..1c9cf94`，使用合成链表及已求值位置，无算术替换或调用钩子，覆盖直线、弯折、未满长度、缩放、平移五种输入。记录在 `reverse/evidence/length-trail-oracle.json`。

## 实现和验证范围

`lengthTrailState` 保留原始模拟节点，仅创建用于渲染的裁剪边界；模拟阶段回收超长部分，保留第一个跨界节点用于下帧插值。诊断接口 lengthCulling 提供 maxLength、ageScale、clipped 和归一化年龄。billboard 与 cylinder 共用该流程。

本次支持 **simulation=2、cullType=1** 的两个已实现截面。力场/噪声/CPU override、precomputed tangent（simulation=3）、cullType=2、star/planar 截面以及停止发射后销毁语义仍未完整复刻；不能据此声称所有长度模式均已支持。粒子采样及物理仍使用现有预览器实现，未验证官方整机同帧像素一致。

- `tests/length-trail.test.cjs`：对照原版五组边界和年龄标量，检查UV、宽度数据路径、寿命独立性、启动阶段及跨界样本保留。
- `tests/ordnance_trail_view.py`：真实模型静态与持续弯折移动，确认长度保持1.5、头尾UV为0/1、尾端截面宽度符合最终size。源码及打包资源均运行。
- 普通年龄拖尾、圆柱/平面截面、端点样条和EXE渲染冒烟回归分别验证，原有材质路径保持不变。
