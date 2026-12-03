# 蓝色信标：粒子方向与绘制分支逆向记录

初次研究只修改 reverse 工具、证据和文档。2026-10-01 按用户要求，将以下已确认行为接入渲染器并更新 EXE：初始方向与散布、类型 7 的当前/出生矩阵朝向、TAIL/TRAIL 固定/速度长度及限长公式。截图用于选择样本，不用来反推常量。

实现位于 `web/particle-geometry.cjs`，粒子版本标记 `official-particle-direction-20261001`。类型 7 的旋转使用 `vsutils.fx` 的行向量矩阵方向；世界空间保留出生时矩阵轴，尚未模拟官方轴打包量化。尺寸打包及 elementScale 尚未完整接入；Lab 仍使用自身随机序列和积分时序，限长使用模拟位置与出生位置的距离。因此这些修改不代表完整官方粒子实现。

新增 35 组原始机器码方向输出作为 JavaScript 回归基准，另测零速度发射器平面、出生朝向保存、旋转方向和尾迹分支。

## 来源与证据等级

分析目标为 SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`，ImageBase `0x140000000`。除明确标注 VA 的地址外，下文地址都是 RVA。

新增不可覆盖的导出批次：

- [particles-006](../reverse/evidence/particles-006/manifest.json)：初始位置、初始速度及生成调用者。
- [particles-007](../reverse/evidence/particles-007/manifest.json)：粒子 shader 注册与数学辅助函数。
- [particles-008](../reverse/evidence/particles-008/manifest.json)：shader 选项设置和常量提交。

批次有重叠，包含通用辅助函数，不能把函数数量当作还原完成度。C 文件是反编译器推断；浮点 ABI 错误较多，关键结论核对了汇编。

证据分为：`binary/static`（机器指令及常量）、`emulated`（隔离执行原始指令）、`official-shader`（同版本 CASC 原始源码）。本轮没有新增编辑器实机画面对照，`officialParityVerified=false`。

## 已连通的生成链路

```text
PAR 内部 v24 字段
  → 1bdda50 初始化缓存 / 1bd68d0 动画更新缓存
  → 1bd93e0 逐粒子生成
      → 1bdaba0 生成初始位置，写 particle+0x48
      → 1bdb820 生成初始速度，写 particle+0x10
      → 局部/世界空间转换、类型 7 朝向打包
  → 1db00d0 从 PAR 字段设置具名 shader 选项
  → particle.fx 对应分支计算顶点
```

这是一段已恢复的依赖关系，不表示已经串通文件打开、旧版本升级、所有调度和设备绘制调用。

## 初始方向：已执行原始机器码验证

函数：[1bdb820.c](../reverse/evidence/particles-006/decompiled/1bdb820.c)、[原始汇编](../reverse/evidence/particles-006/decompiled/1bdb820.asm)。调用者：[1bd93e0.c](../reverse/evidence/particles-006/decompiled/1bd93e0.c)。

内部 v24 字段与缓存对应关系由初始化和动画更新的读写共同确认：

| 字段（community schema 名） | PAR 引用起点 | initValue | runtime 缓存 |
|---|---|---|---|
| emissionSpeed1 | 0x0c | 0x14 | 0x2b0 |
| emissionSpeed2 | 0x20 | 0x28 | 0x2b4 |
| emissionAngleX | 0x34 | 0x3c | 0x2b8 |
| emissionAngleY | 0x48 | 0x50 | 0x2bc |
| emissionSpreadX | 0x5c | 0x64 | 0x318 |
| emissionSpreadY | 0x70 | 0x78 | 0x31c |

`emissionType==0`、variation 曲线关闭时：

1. AngleX、AngleY 乘 RVA `0x3300698` 的 float32 常量 `0.01745329238474369`，即度转弧度。
2. SpreadX、SpreadY 没有同样的转换。抽取 `phi ~ U(pi-SpreadX, pi+SpreadX)`，再抽取 `theta ~ U(-SpreadY, SpreadY)`，这里的 pi 来自 RVA `0x32db600`。散布在此消费点以弧度参与运算。
3. 基础方向为 `(sin(phi)*cos(theta), sin(theta), -cos(phi)*cos(theta))`。
4. 先绕 Y 轴转 AngleY，再绕 X 轴转 AngleX，最后乘速度。矩阵顺序按列向量写为 `Rx(AngleX) * Ry(AngleY) * d`。
5. additionalFlags bit0 决定是否从两项缓存速度之间随机；variation 曲线另有路径，本轮未做其机器码验证。

零散布时公式约化为：

```text
v = speed * (sin(Y), -sin(X)*cos(Y), cos(X)*cos(Y))
```

| AngleX | AngleY | speed | 原始机器码输出（舍入显示） |
|---:|---:|---:|---|
| 0 | 0 | 5 | (0, 0, 5) |
| 90 | 0 | 5 | (0, -5, 0) |
| 0 | 90 | 5 | (5, 0, 0) |
| 45 | 30 | 5 | (2.5, -3.061862, 3.061862) |

注意：`253a400` 有小角度快速路径，`253a443` 使用打包 SIMD 三角函数，Ghidra 对 XMM 返回值的推断不能直接当 C ABI 使用。验证器执行的是这些原始辅助指令，没有替换为自写 sin/cos 回调。

[验证脚本](../reverse/verify_particle_spawn.py)与[结果](../reverse/evidence/particle-spawn-machine-code.json)：207 组方向/散布测试、5 组其他模式测试通过。方向分量最大绝对误差 `5.404227520600102e-06`，比较容差 `5e-5`。其他模式包括归一化径向、零位置、沿正负 Z 和外部输入方向；径向使用 RSQRTSS 近似，采用独立的 0.003 容差。

限制：合成 runtime、固定有效 PRNG 状态、variation 曲线关闭；没有验证实际引擎种子初始化、逐帧调用顺序、类型 3 随机球方向、完整生成函数或像素一致性。

## 类型 7 的朝向不是速度方向

[particle.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/particle.fx) 的 `UnpackNormals` 明确区分：

- localSpace：从当前 `p_mPRWorldTransform` 第 0、1 行取得并归一化 right、up；forward 为它们的叉积。
- 世界空间：从顶点 `vInterpolator2` 解包出生时记录的 right、up，除以 255、映射到 [-1,1] 后归一化。

`1bd93e0` 世界空间的类型 7 分支确实将归一化矩阵轴映射到整数并打包，写到 `particle+0x20/+0x24/+0x28`；可与 shader 中三项的解包排列对照。局部空间分支使用当前矩阵，因此零速度不会使这个平面退化。此结论为 binary/static + official-shader，尚未对整个打包函数进行机器码测试。

## 文件标志已追到具名 shader 选项

注册：[1dc1a10.c](../reverse/evidence/particles-007/decompiled/1dc1a10.c)，单例由 `ac8c0` 在 VA `0x148ba3be0` 创建。设置：[1db00d0.c](../reverse/evidence/particles-008/decompiled/1db00d0.c)。[恢复的名称与地址](../reverse/evidence/particle-bindings.json)。

| shader 选项 | 描述对象 VA | PAR v24 消费逻辑 |
|---|---|---|
| b_iInstanceType | 0x148ba4028 | particleType at 0x304 |
| b_localSpace | 0x148ba4038 | additionalFlags bit3 为 0 时设置 |
| b_useProceduralPosition | 0x148ba4048 | 基于类型、flags、噪声/风/killSphere 等条件选择 |
| b_fixedTailLength | 0x148ba4098 | flags bit20，mask 0x100000 |
| b_clampedTailLength | 0x148ba40a8 | flags bit18，mask 0x40000；类型 9 强制关闭 |

不只依据注册字符串猜用途：设置函数的目标地址与注册对象一致，字段读取与位运算保留在汇编中。

`particle.fx` 的 TAIL/TRAIL 顶点分支：先取原速度长度，再按需要变换局部速度方向。固定长度使用 ratio；非固定长度使用 `max(ratio, speed*ratio)`。乘插值后的 size 与 elementScale 形成顶点偏移；TRAIL 还减去一段方向偏移，TAIL 没有这一项。

`CalculatePositionAndVelocity` 的 clamped 分支还根据出生位移限制 ratio。该分支对 fixed 的临时长度计算包含 speed，而后面的顶点 fixed 分支不包含，必须忠实保留两处代码的区别，不能凭字段名统一成一个“合理”公式。

## 尺寸与缩放：已确认阶段，尚未宣称最终尺寸完全还原

`1bd93e0` 在 particle+0x58/+0x5a/+0x5c 存储三项尺寸：乘 RVA `0x337e744` 的 128，再乘相应缩放比，截断到整数并存入 16 位字段。缩放比默认 1，特殊路径根据矩阵基向量长度计算。

`particle.fx` 对输入尺寸使用 `vSize*(1/256)`，生命周期插值后再乘 elementScale。`1c94980` 提交的 elementScale 为三个矩阵基向量长度的最大值。

后续已追到 `1c94100` 的原样顶点复制与 ±1 角点，普通路径已接入尺寸打包和 elementScale。完整证据、机器码验证以及 BBSC/UV 更新见 [BEACON_TRANSFORMS.md](BEACON_TRANSFORMS.md)。复制发射器和 variation 等路径尚未全部还原。

## 蓝色信标仍未解决的部分

样本：`reference-library/Assets/ui/feedback/aibeacondetect/aibeacondetect.m3`，SHA256 `591717e2349f9cc86cee605a6e2568f59045a35d373b5a49a0ebacbdb97accfa`。三个粒子类型为 0、7、1；文件使用 **PAR v12**，不能直接套用内部 v24 的字段偏移。

更新前渲染器的零角度 +X 公式和类型 7 速度定向与上述官方内部路径不符，已具备修改算法的证据。不过整个截图的差异尚未归因完成：

1. 追旧版 PAR v12 → 内部 v24 升级，确认缺失标志及默认值如何补齐。
2. 追骨骼矩阵求值及 billboard 标志。模型含 Cylinder00、Plane010、Plane017 等网格骨骼；不能把所有圆筒和上方图案都当成粒子。
3. 追粒子顶点声明、offset/UV 排列及网格 UV 动画，确定完整尺寸和贴图方向。
4. 追生成时序和 Birth/Stand 切换，之后再用编辑器预览作验收。

## 复现与查询

在 m3-effects-lab 内执行：

```powershell
D:\Python\python.exe -B reverse/verify_particle_spawn.py
D:\Python\python.exe -B reverse/query.py --batch particles-006 get_function --args '{"rva":"0x1bdb820","format":"asm"}'
D:\Python\python.exe -B reverse/query.py --batch particles-008 get_function --args '{"rva":"0x1db00d0","format":"c"}'
```

模拟器只加载经 SHA256 固定的 PE 页和合成内存，不启动编辑器，也不执行操作系统导入。原始客户端文件保持只读。
