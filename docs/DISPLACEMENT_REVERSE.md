# 紫色光圈：背景位移材质还原（2026-10-01）

目标是参考库「紫色的光圈」：`aiur_voidtendril_voidzone_missile_cursor_effect.m3`。本次没有修改模型或贴图。

## 模型结构与原先缺失的原因

MATM[0] 指向 DIS_v4[0]，由 PAR_v24[0] 的 type7 定向粒子使用。MATM[1] 指向标准材质，用于紫色圆环网格。原查看器仅解析和提交标准/复合材质，type2 被跳过，因此缺少光圈内部的空间扭曲。

DIS.strengthFactor 初值为 76.599998；normalLayer 使用 `VortexDisplace.dds`，strengthLayer 使用 `VortexHeight.dds`。两层的 UV 字段采用动画引用结构，但该模型并没有对应的 STC 数据，实际使用初值。文件中粒子透明度三键为 0→255→0；不能直接把它理解为运行时必定到达 1，必须先经过下面的颜色编码。

## 强度过大与 Stand 不旋转的修正

2026-10-01 追加：先前测试验证了位移公式后半段，没有覆盖颜色控制点编码，因此不足以证明完整强度正确。

- 官方 `1bdda50` / `1bd68d0` 调用 `1c90950`，用 **sizeAnimationMiddle** 预处理 Bezier 颜色。该函数以 float32 计算控制点，然后执行 `max(Q,0)*255+0.5`、截断、取低 8 位；它不是简单 saturate。解码常量为 `0.003921560011804104`，不是双精度的精确 `1/255`。
- 目标模型中 sizeAnimationMiddle≈0.996，Alpha 的浮点控制点约 125.5，但编码后的中间 Alpha 是 **3**。GPU 的 `ribbonparticlecommon.fx` 直接对编码后的三键做 Bezier 插值，峰值为 `1.5/255≈0.00588235`。旧查看器保留未编码的巨大浮点控制点，导致 Alpha 长时间被钳制为 1，显著放大扭曲。
- [原始机器码验证](../reverse/evidence/particle-color-machine-code.json)：`reverse/verify_particle_color.py` 在 Unicorn 内执行官方 `1c90950`，516 组输入与实际 JavaScript 实现逐字节一致。此修正没有改变文件的 strengthFactor，也没有添加视觉补偿倍率。
- Stand 的本地周期是 266ms；标准材质 diffuse、alphaMask、emissive 的 UV offset 位于 **GLstand_Loop**，周期 **10000ms**。diffuse/alphaMask 从 `(0,-0.01)` 到 `(1,-0.01)`；emissive 从 `(0,0)` 到 `(0,-1)`。旧查看器只查 Stand 的 STC，遗漏了这三条 UV 动画。
- `web/animation-tracks.cjs` 为预览启用命名 GLStand 组，并保留本地轨道优先；并发轨道使用独立的模型播放时间。本地循环不重置全局时间，暂停会冻结两者，seek 会确定性重建。骨骼和材质共享轨道选择。未自动启用其他动作的 concurrent STC。
- 官方 `1ba9940` / `1baa250` 的动画求值使用活动动画节点各自的时钟，并对循环轨道取模。**自动启用 GLStand 和本地冲突优先级目前是预览策略，尚未完整还原官方动画调度器**；该模型三条 UV 轨道与本地 Stand 无冲突。

`tests/purple_ring_view.py` 在实际 Qt WebGL 中检查 UV 数值、跨本地循环的画面变化、关闭 UV 动画的静态对照、全局循环、暂停和重复 seek；可使用 `--packaged` 验证 EXE 资源。

## 官方证据及换算

分析对象：SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。

- [材质更新 1ca46f0](../reverse/evidence/materials-current/decompiled/1ca46f0.c)：将 DIS.strengthFactor 动画求值写入 runtime+0x90。
- [材质常量 1ca4d20](../reverse/evidence/materials-current/decompiled/1ca4d20.c)：分别除以 view+0x254/+0x258，乘两个 runtime alpha 的积及常量 0.1。
- [本次新增相机证据 1b62050](../reverse/evidence/displacement-001/decompiled/1b62050.c)：上述两个值是单位视深处的投影视野跨度，与投影矩阵屏幕轴缩放互为 `extent * projectionScale = 2`。它们不是窗口像素宽高。
- [原始机器码验证](../reverse/evidence/displacement-machine-code.json)：实际执行相机函数及 1ca518f..1ca5208，18 组相机和 72 组材质强度全部通过。仅将全局 FOV 约定查询替换为两个已知分支；tan 和矩阵构造使用原始代码。使用合成完整视口，不涉及裁剪视口。

查看器使用的等价公式：

```text
strength2D = strengthFactor * materialAlpha * 0.1 * [projection[0], projection[5]] / 2
normalXY = sample(normalTexture).alphaGreen * 2 - 1
normalZ = sqrt(max(0, 1-dot(normalXY,normalXY)))
worldNormal = normalize(T*normalX + B*normalY + N*normalZ)
viewNormal = viewMatrix * worldNormal
mask = strengthLayerColor.a * saturate(particleColor.a)
offsetUV = viewNormal.xy / positiveViewDepth * strength2D * mask
result = sceneColor(screenUV + offsetUV)
```

源公式来自 [psdisplacement.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/psdisplacement.fx)。SC2 以视图 X/Z 为屏幕轴、Y 为深度；WebGL 转为 X/Y 屏幕轴、-Z 为深度，帧缓冲纹理坐标原点在下方。

法线解码来自 psmateriallayer.fx，TBN 转换来自 pslighting.fx。目标贴图为 DXT5，红通道恒 255、蓝通道恒 0，方向信息在 alpha/green；本次使用该 DXN 风格路径。不能由 DXT5 扩展名推断所有法线图都使用这一编码。

## 定向粒子的特殊规则

particle.fx 的 UnpackNormals 和第二次 NBT 计算规定：type7 使用发射器的 right/up/cross 作为 T/B/N；粒子几何自身的 rotation 不额外旋转这个 NBT。世界空间粒子保留出生时的发射器轴；局部空间粒子使用当前轴。相机位于背侧时，三个基向量一起翻转。

此处沿用查看器既有发射器轴缓存，没有新增模拟规则。常规 billboard 使用旋转后的 right、-up、cross(right,up)。不能对 type7 统一使用相机朝向法线。

## 实现及验证

- `app/m3file.py` 导出 displacementMaterials，解析名称和两层贴图引用。
- `web/displacement.js` 拷贝当前帧颜色到独立纹理，再绘制位移粒子；关闭颜色混合、启用深度测试、关闭深度写入。每次重画重新取源，避免暂停时逐帧反馈积累。
- 使用与标准材质共用的层参数/UV 公式，支持两层的独立 UV 动画、wrap、strength channel、brightness、invert、multiply/add、clamp 和 scalar Fresnel。
- 支持 PAR type0/1/7 及复合材质中的此类子通道。窗口尺寸变化会重分配背景纹理；关闭或切换模型会释放资源。
- 源码/打包资源测试：`tests/displacement_view.py [--packaged]`。用真实模型验证零强度/零遮罩/零顶点透明度、重复 seek、动画变化、窗口缩放和模型重载。测试仅在内存中改变报告参数，不改原始素材。
- 常量法线 GPU 夹具验证屏幕 X/Y 偏移和两种距离：从无位移截图独立计算双线性采样值，要求取样位置颜色变化超过 8/255；1764 个有效像素、最大误差小于 1/255（允许阈值 3/255）。

## 尚未验收的范围

未宣称与官方逐像素一致。当前在标准网格、普通粒子和条带之后绘制此位移 pass；完整的跨材质优先级、多个位移 pass 的引擎调度尚未还原。没有实现官方可选 distortionDepthFix 的偏移位置深度检测；已有几何深度测试仍有效。预览地面现已写入几何深度，地下位移片元会被遮挡，见 [地面深度遮挡](GROUND_DEPTH.md)；这不等于已实现 distortionDepthFix。

其他法线格式的运行时开关、粒子 vertexAlphaStrength 的完整特性选择、identity-basis 特例、网格/条带位移，以及非普通 UV 投影仍待进一步逆向。此目标的 alpha/green 贴图路径和 type7 坐标基有对应证据，强度换算不含按截图调出的补偿系数。

观察时可勾选「地面」：纯色背景本身没有可见纹理，即使采样坐标改变，也可能看不出折射。
