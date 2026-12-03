# 带端点的样条条带：红色闪电光束

基准：SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。地址均为 RVA。实现修订 `official-ribbon-endpoints-20261001`。

## 缺失原因

素材“红色闪电光束,较细”是 `alarak_coop_airattack_missile.m3`。它包含 9 个 PAR_ 和 2 个 RIB_，两条 RIB_ 均引用 SRIB v0。此前仅实现移动发射器的拖尾，没有读取 SRIB，因此 `active=0` 时两条端点光束完全没有几何体。不是 DDS 搜索失败。

现在从起点骨骼 12/13、终点骨骼 9/10 和动画参数生成条带。Stand 1 秒时两组 size 分别为 `[1.2,1.6,0.8]` 和 `[0.4,0.4,0.4]`；静态 initValue 为零不能用于判定可见性。

## 原始代码证据

- `1cba850`：RIB_ v9 的引用验证、760 字节步长。
- `1be3df0`：从 RIB+0x1b8/+0x1bc 取得首个 SRIB，存入实例+0x270。
- `1be42d0`：复制 SRIB 开头四个 float3，CPU 路径建立 32 个样条采样点。不是把 ribbonDivisions 直接用作点数。
- `1c9d760`：读取终点骨骼（SRIB+0x30），计算四个控制点及三次 Bézier 位置；宽度先乘 0.5，颜色解码为 0..1。
- `1be0120`：SRIB+0x34/+0x48 动画引用分别写到实例+0x374/+0x378，用作两侧切向量缩放。
- `1db1320`：有端点且没有噪声时可使用 GPU spline；有噪声走 CPU legacy。该素材两条均启用噪声。
- `1c56690`：CPU 样条噪声。三维噪声的自变量是 `t * surfaceNoiseNumberOfWaves`、`clock * surfaceNoiseFrequency`、分量通道 `0/0.33/0.66`。端点衰减长度为 surfaceNoiseScale，幅度为 surfaceNoiseAmplitude。
- `a28c0` → `2ce34d0` → `2ce3fd0`：默认噪声对象使用种子 0 初始化。`2ce3770` 为梯度噪声求值，平滑插值为 `t²(3-2t)`。其浮点 ABI 未被 Ghidra 自动识别，`ribbon-004` 中空的反编译 C 不是函数真实行为；以完整 ASM 和机器码执行验证为准。
- `1dc2580` / `1c5a410`：着色器常量注册与四个控制点、size、color 上传。
- 官方 `ribbon.fx`：Bézier/hodograph、billboard 截面、宽度再乘 0.5、UV 分量交换。

导出证据位于 `reverse/evidence/ribbon-001` 到 `ribbon-004`，包含二进制哈希及已验证引用。

## SRIB v0 的语义修正

保留冻结的社区 XML 和 layouts.json，解析报告通过 endPointValues 添加正确语义，避免破坏其他布局和旧资料的可追溯性。

| 偏移 | 含义 | 解析报告 |
|---|---|---|
| 0x00 | 起点局部位置 float3 | controlPoints[0] |
| 0x0c | 起点局部控制向量 float3 | controlPoints[1] |
| 0x18 | 终点局部控制向量 float3 | controlPoints[2] |
| 0x24 | 终点局部位置 float3 | controlPoints[3] |
| 0x30 | 终点骨骼索引 uint32 | boneIndex |
| 0x34 | 起点控制向量缩放动画 | startTangentScale（旧 unknown3） |
| 0x48 | 终点控制向量缩放动画 | endTangentScale（旧 unknown4） |

社区表中 `length`、`tangent1` 和前面的 unknown 字段覆盖了上述控制点区域，**不能当作真实长度动画编辑**。本修正不会改写原始 M3。

起点 CP0 保留局部位置；CP1 先乘起点切向缩放再按 RIB yaw/pitch 旋转。CP2 乘终点切向缩放，CP2/CP3 按 SRIB yaw/pitch 旋转。随后分别应用起点、终点骨骼矩阵。RIB flags 的 0x8000 位决定 yaw/pitch 调用顺序（未置位时交换）。输出世界空间后加上由起点矩阵变换的局部噪声，与在起点局部空间采样后整体变换等价。

当前 CPU 路径净半宽为插值后的 size × 0.25（实例数据 ×0.5，shader ×0.5），不能把原始 size 直接用作半宽。UV0 横向为 1→0，沿光束为 1−t；遵循 EmitRibbonUV 的 yx 排列。

## 验证与边界

`reverse/verify_ribbon_noise.py` 在 Unicorn 中执行原始初始化、噪声和角度旋转代码，不启动编辑器。303 组噪声输入与 JavaScript float32 实现逐值完全一致；5 组旋转矩阵误差小于 4e−7。默认初始化所得查找表保存为 web/ribbon-noise-table.json；这些数值只用于本地兼容研究，不代表获得游戏内容的再分发授权。

`tests/ribbon_view.py` 验证真实模型两条共 62 个线段、动画非零宽度、7 处中段像素、相同 seed/time 的几何重现（截图每通道允许 1/255 的帧缓冲舍入差异）、暂停相机旋转不改变世界中心线。`tests/render_smoke.py` 在打包 EXE 中重复中段检查，同时检查普通网格、普通粒子、纯粒子和 REGN UV 模型。

当前新增范围为 billboard 端点样条；其他截面、力场、随机变化通道、复杂时钟/消亡裁剪、非均匀缩放和完整材质着色仍未全部复刻。GPU 样条的 32 个采样点仍由 JavaScript 生成；未声明所有浮点累加及上传精度均与 GPU 一致。默认种子 0 不保证与每个编辑器运行实例的噪声相位相同。仍不声明官方逐像素一致，截图亮度和线条细节需要在相同相机、时间、场景照明下继续验收。


## 2026-10-01：头尾多余折线

适用复现素材 `alarak_attack_beam.m3`，同时回归同名 `alarak_attack_beam_strong.m3` 和较细的 `alarak_coop_airattack_missile.m3`。普通版一条无噪声 RIB 走 GPU spline，另一条含噪声走 CPU legacy；两条的短控制向量约 0.01，原预览器的端点截面容易近乎转到光束方向，形成两端亮折线。

- GPU 路径：新导出 `ribbon-endpoints-001/1c59650` 的 technique=1 分支调用 `1c58640`。`ribbon-endpoints-002/1c58640` 写入 vertex.position=(t, contractedT, 1-t, 1-contractedT)，其中 contractedT=float32(t*0.99+0.005)。常量分别位于 RVA `33788ac`、`3368574`。官方 `ribbon.fx` 用原 t 算位置，用 contractedT 算 hodograph。旧 `.0001.. .9999` 截断并非此语义，现已替换。
- CPU 路径：`1c56690` / `1c571d0` 把未扰动的相邻节点写入 vertex.prev/next；缺少邻居时使用 `2*currentPosition-existingNeighbor`。shader 的切向为 next-prev。旧实现在 t<0 或 t>1 继续求 Bézier，不等价；现在按上述规则反射缺失邻居，中段仍使用原相邻节点。
- 路径选择：`1db1320` 中 flags bit9 强制 CPU，噪声幅度大于 float32(0.001) 时走 CPU。当前端点 billboard 实现沿用该判别。未添加素材名称特判，也未移动端点、缩短光束或修改纹理。

`reverse/verify_ribbon_endpoints.py` 执行原始 `1c56690` 整个函数及原始噪声初始化，生成 36 组首/中/尾邻接样例；另直接执行 `1c588e9..1c58904` 的 GPU 参数指令，生成 37 组收缩参数样例。`tests/ribbon-geometry.test.cjs` 对照这些机器码输出，并保留 303 组噪声及 5 组旋转验证。候选 GPU 路径使用 synthetic runtime/cache；此处没有运行完整官方渲染器或声明逐像素一致。
