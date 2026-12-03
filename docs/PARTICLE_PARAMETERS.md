# M3 粒子参数说明 · 研究版

适用研究基准：SC2 5.0.15.96516。这里区分文件布局、引擎行为、预览器实现和视觉验收，不能相互替代。本文不声称所有字段已经正确解码。

完整版本偏移见 [FIELD_INDEX.md](FIELD_INDEX.md)，机器可读布局见 `schemas/layouts.json`，证据及修正见 `schemas/semantics.json`。字段表由冻结的社区 `structures.xml` 生成，原始未知字段和旧名称保留，避免无法追溯。

## 1. 文件如何成为粒子

MD34 文件头指向由 16 字节条目组成的块索引表。块条目记录 tag、文件偏移、记录数量和结构版本。Reference 是 12 字节的数量、块索引和标志，不能当作文件偏移。客户端先做边界校验和版本转换，再把引用解析为内存地址。

这一客户端的目标布局包含 MODL v29（856 字节）、PAR_ v24（1496 字节）、RIB_ v9（760 字节）。旧文件可以先转换再进入这些处理函数。v23 的 PAR_ 为 1492 字节，v24 在中间增加字段，不能只按尾部补零。

PAR_ 描述发射器；PARC 描述副本；RIB_ 是独立条带系统；FOR_ 描述力场。粒子用 boneIndex 获取变换，通过 materialReferenceIndex 查 MATM，再定位实际材质。CMP_ 是复合材质，不是标准材质的别名。

## 2. 时间与动画引用

FloatAnimationReference 长 20 字节：8 字节 header，initValue、nullValue 和结尾字段。header 含 interpolationType、animFlags、animId。动画值通过序列关联的 STG_/STC_/STS_ 和 SD 数据求出；无可用通道时使用初始值。

发射器动画时间决定“现在新生粒子的发射速度/颜色/发射率等”。每个粒子的寿命时间决定“这个粒子活到现在应多大、多透明”。两者必须分离。

`t = clamp((now - birth) / (death - birth), 0, 1)`

useLocalTime、scaleTimeByParent 和 simulateOnInit 会进一步影响引擎时间。预览器的固定步长重放不等于完整复刻这些引擎环境行为。

## 3. 生成数量与初始状态

- emissionRate：连续发射率，先动画求值，再与时间步相乘。
- partEmit：爆发数量，需要检查当前时间步跨越的关键帧，不能每帧重复生成该键值。
- 小数数量积存在发射器中，取整部分生成粒子，余数保留。
- maxParticles：文件给出的上限。引擎还用缓冲预算及粒子记录步长限制容量。Lab 为避免超大预览另设每发射器 10000 个上限，达到时返回 limitReached。
- additionalFlags 的 0x1、0x2、0x4 分别开启速度、寿命、质量的区间随机。生成时采样，不能每帧重新随机。
- 尺寸随机的三阶段值使用相关随机权重，不应把三段视为完全无关。

客户端随机浮点生成路径把随机位组成 `[1,2)` 浮点数后减一，再做 `a+(b-a)*u`。底层 PRNG 的一步状态更新现已恢复，并通过 4096 步原始机器码模拟验证；种子初始化、状态归属及调用顺序仍未恢复，见 [反编译证据](REVERSE_PIPELINE.md)。Lab 使用独立固定种子随机数，保证自身可重复，但不声称与 SC2 逐粒子一致。

## 4. 空间与方向的重要修正

`particleType=5` 是地形定向粒子（`PARTICLE_TERRAIN_ORIENTED`），不使用面向相机的 billboard 基底。方向投影到地形切平面，再应用粒子旋转和尺寸。Lab 当前使用无地形场景的水平法线 `(0,0,1)`；字段来源、官方公式及验证范围见 [TERRAIN_PARTICLES.md](TERRAIN_PARTICLES.md)。

`additionalFlags & 0x8` 是世界空间行为。模型粒子路径中，置位时使用保存的位置；不置位时再乘发射器矩阵。绘制矩阵设置路径提供了另一处佐证。社区 XML 将此位叫 trailingEnabled，这个名字不能直接当语义。

实际子粒子拖尾使用 flags 的 0x80000 以及 trailingParticlesIndex、trailingParticlesChance、trailingParticlesRate。速度拉伸 billboard、子粒子拖尾和 RIB_ 条带是三种不同机制。

emissionType 的生成代码包含按角度、径向、正负 Z、随机方向、形状方向等分支。方向角 emissionAngleX/Y 在已跟踪代码中乘 π/180。散布缓存被直接用于另一组角计算，导出阶段是否换算还需要核对，不能自动假定和方向角同单位。

rotationFlags 不是只包含旋转。0x8 会把初速度投影到 XY 平面，在水平速度非零时保持原三维速度大小；0x10/0x20 还涉及继承缩放。

发射形状枚举、内外形状裁剪、mesh/spline 采样分布尚未全部恢复。Lab 的常见形状采样只能作为预览实现。

## 5. 生命周期曲线

particleSizes1/2 的三个分量是初始、中间、结束尺寸，不是 XYZ 缩放。rotationValues 同样包含三阶段值。颜色的 initial/middle/final 各自包含 RGBA。文件 COL 的字节顺序是 BGRA；Lab API 始终接受 RGBA 0–255。

曲线函数输入：归一化年龄 t、中间时间 m、保持时间 h、三阶段值 A/B/C 和插值模式。

| 模式 | 运算 |
|---|---|
| 0 | `[0,m]` 线性 A→B，`[m,1]` 线性 B→C |
| 1 | 每段归一化后用 `u²(3−2u)` 插值 |
| 2 | 二次 Bezier，先变换中间控制点 |
| 3 | 线性到 B；在 `[m−h,m+h]` 保持；再线性到 C |
| 4 | 前段 Bezier(A,B,B)，保持 B，后段 Bezier(B,B,C) |

模式 2 的预处理：

```
Q = (B - (1-m)^2*A - m^2*C) / (2*m*(1-m))
value(t) = (1-t)^2*A + 2*t*(1-t)*Q + t^2*C
```

因此文件里的 B 是指定中间值，不是可以直接带入的控制点。m=0/1 会出现除零边界，Lab 编辑接口要求中间时间严格位于 (0,1)，预览对退化输入做防护；该防护不是客户端逐指令仿真。

RGB 和 Alpha 在模型粒子路径分别使用 colorAnimationMiddle/alphaAnimationMiddle、colorHoldTime/alphaHoldTime；共用 colorSmoothingType。旋转使用自己的中间时间和保持时间。另一个实际观察是：Bezier 预处理调用点给颜色、旋转也传入 sizeAnimationMiddle。这个不直观的行为需要保留证据，不能凭名字“修正”。

普通粒子的颜色还有不可省略的编码步骤：`1c90950` 计算 Bezier 控制点后，先钳制负值到 0，再以 float32 执行乘 255、加 0.5、截断，最后取低 8 位。大于 255 的值会回绕，不能按浮点控制点直接插值，也不能替换为饱和到 255。官方 `ribbonparticlecommon.fx` 对编码后的颜色插值。516 组原始机器码对照已通过，见 [紫色光圈修正](DISPLACEMENT_REVERSE.md) 和 `reverse/evidence/particle-color-machine-code.json`。随机颜色混合的完整量化链仍未逐指令验收。

## 6. 运动

PAR_ v24 的 +0xB0 与 +0xB4（XML 的两个 unknown 字段）实际按 float 读取，分别参与 X/Y 加速度，与 +0xB8 的 zAcceleration 组成向量。

正时间步且尚未进入碰撞阶段时，CPU 核心更新可概括为：

```
k = min(drag / mass, 1/dt)
vNew = vOld + (accelerationAndForces - k*vOld)*dt
pNew = pOld + (vNew + windMultiplier*sceneWind)*dt
```

Lab 使用这个阻力上限和先速度后位置的积分顺序。本地 FOR_ 通道已支持球形径向力及 v1 标志升级，见 [粒子力场](PARTICLE_FORCES.md)。场景风、地图重力、外部世界力场、碰撞环境仍需单独提供和实现。读取字段不代表这些外部环境已存在。

噪声路径观察到：时间坐标为 age×noiseFrequency，另一个坐标含 t×noiseCohesion 加每粒子相位。noiseEdge 控制出生初期幅度爬升。底层噪声函数尚未还原，Lab 不用任意正弦噪声冒充该算法。

## 7. 图集、几何与材质

列/行数、columnWidth/rowHeight、第一阶段起止帧、第二阶段结束帧、阶段比例等进入绘制常量。已跟踪路径未上传名为 phase2StartImageIndex 的那个字节，不应仅凭旧名字推断行为。精确舍入、边界和 shader 选帧尚需验证。

particleType 决定几何处理，lengthWidthRatio 在部分分支与速度及尾长限制共同使用。模型粒子需要加载另一个模型，不是贴图四边形。RIB_ 需要连续段与端点信息，也不能用独立 billboard 替代。

材质包括纹理通道选择、粒子图集标志、UV 动画、透明遮罩、发光、混合、深度、排序等。常见混合枚举按社区定义：0 Opaque、1 Alpha Blend、2 Add、3 Alpha Add、4 Mod、5 Mod2x。完整 shader 与组合行为仍需客户端核对。

LAYR.colorChannelSetting 按社区布局定义：0 RGB（Alpha=1）、1 RGBA、2 Alpha、3 Red、4 Green、5 Blue。单通道复制到 RGBA；不能把 0/1 颠倒。此枚举仍需官方着色器逐项对照。

Lab 当前提供基础纹理、透明遮罩、发光、混合和复合材质逐层预览，不能作为所有层类型或光照的等价实现。

## 8. 证据定位

以下为模块 RVA，绝不是磁盘文件偏移或跨版本稳定地址。

| 行为 | 编辑器 | 客户端 |
|---|---|---|
| PAR_ 校验与引用修复 | 0x1CBA750 | 0x13488B0 |
| 初始化 | 0x1BDDA50 | 0x128F0A0 |
| 寿命标量曲线 | 0x1C95C40 | 0x1323610 |
| CPU 模拟 | 0x1C96670 | 0x1324040 |
| 绘制常量 | 0x1C94980 | 0x1322350 |
| 模拟路径判定 | 0x1DB0980 | 0x142A000 |

PAR_ 校验、曲线函数、路径判定分别比较了 75、192、27 条规范化指令，排除地址差异后相同。其他条目经过特征定位/局部核对，不应表述为完整函数已逐指令比较。

## 9. 写入与 AI 使用规则

先 inspect_model，再根据字段说明修改。edit_particles 当前只修改已有 PAR_ 的明确字段，不重建全部文件，未知字节保留。对动画引用字段，静态覆盖会把对应引用 header 设为不再查动画通道；原动画块保留。这一行为必须向作者展示。

create_effect 从模板派生新 M3，保留骨骼、材质和纹理依赖；并不具备任意拓扑的从零建模能力。文件写出后必须重新读取并渲染。截图、字段解析和官方客户端验收是三个不同的验证步骤。

仅当字段语义、文件读回及官方视觉对照都通过，才能将一个功能标为“已验收”。当前所有截图结果的 officialParityVerified 均为 false。

## 端点光束与 SRIB 修正

见 [SPLINE_RIBBONS.md](SPLINE_RIBBONS.md)：SRIB 开头 48 字节是四个控制点，社区表中的 length 不是长度动画。包含官方端点变换、宽度、UV、噪声证据和当前验证范围。

## 网格表面发射

`emissionAreaType=7` 使用 `emissionRegions` 指定网格的蒙皮后三角形，而非发射器辅助骨骼的位置；详见 [MESH_EMISSION.md](MESH_EMISSION.md)。
