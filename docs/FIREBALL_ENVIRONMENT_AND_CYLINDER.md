# 红黑色火球：环境颜色层与圆柱条带

复现素材：`Assets/effects/protoss/alarak_coop_sacrifice_missile/alarak_coop_sacrifice_missile.m3`（参考库“红黑色的火球燃烧火焰”）。2026-10-01 修订：`official-environment-layer-20261001` / `official-cylinder-ribbons-20261001`。

## 两个已确认的缺项

Smoke、Smoke2 标准材质的 diffuse 为纯黑，evioLayer 为 RGB(191,0,0)，evioMaskLayer 使用 Storm_FireTile2_Yellow 的绿色通道。原渲染器完全忽略环境层，所以这些烟雾只有黑色。此处的 Envio 是材质环境颜色通道，不等于开启全局环境光，也不是对所有效果增加曝光。

模型的 RIB0 为 cylinder/type 2、5 边、size=[6,2,2]、世界空间、骨骼缩放约 0.1。原实现将所有非端点条带画为 billboard 平面，而且直接用 size 当半宽，造成贯穿画面的细长红线。新增圆柱分支按原始截面及宽度构造；没有修改 M3/DDS 或按素材名特判。

## 环境材质公式

官方 `psmaterial.fx` 的 ApplyEnv 及其调用处（约79、279–338行）规定，环境层在 emissive 之后、vertex tint 之前计算。令 E 为处理后的环境 RGBA，M 为处理后的遮罩：

- 没有遮罩：M 的四个分量均为 E.a。
- 有遮罩：若遮罩通道选择 RGBA，则先 M.rgb *= M.a；随后 M *= E.a。
- 环境光照颜色 L = E.rgb * (constant + diffuseLight * diff + specularLight * spec)。
- layerBlendType=0：C *= L * M.rgb。
- layerBlendType=2：C += L * M.rgb。
- layerBlendType=3：C = lerp(C,L,M.a)。
- 其他操作不改变 C。不能套用通用 CombineLayerColor 的 MOD2X 或无 alpha ADD。

CPU `1da4a50` 仅在 envDiffMult>0 或 envSpecMult>0 时启用 EnvioMultipliers；未启用时使用 (1,0,0)，不是无条件采用 envConstMult。`1c14ec0` 提交 MAT+0x34/+0x38/+0x3c。证据位于 `reverse/evidence/materials-current/decompiled` 和 `reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders`。

支持常量与现有普通 UV / flipbook 坐标（0、1、6、9、10）；任一活动环境层需要未实现的反射/投影坐标时，整组环境计算保持禁用。反射 cubemap、完整官方光照、HDR/bloom、随机 UV 起始相位尚未补全。粒子普通 UV 仍使用现有的 base UV，不能据此宣称支持任意环境映射。

## 圆柱代码依据

二进制为 SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`；以下均为 RVA。

- `1c58080`：cylinder 截面有 sides+1 顶点，角度 i/sides*2π，offset=(cos,sin)，横向 UV=i/sides；末点强制为 (1,0)、UV=1。使用 `ribbon-endpoints-001` 的反编译证据。
- `1be0120`：size 三个动画值写入 runtime+0x3b0/+0x3b4/+0x3b8。
- `1be2100`：世界空间时取骨骼三条轴长度的最大值作为出生缩放；局部空间取1。三个宽度值先乘 0.5 再乘此缩放，记录在节点+0x84/+0x88/+0x8c。常量 RVA 32d1364 的 float 为0.5。宽度在出生时捕获，不能随当前骨骼缩放追改已离开的世界空间节点。
- 同函数从 yaw/pitch 旋转矩阵的第三轴生成速度；零角为局部 +Z。模拟类型2/3/4记录归一化的负骨骼 X 轴作为 up；程序化类型0使用 Y 轴。`1db1320` 根据强制CPU、力场副本、噪声及其他标志选择类型；目标带力场副本，走 legacy。
- `ribbon.fx`：生命周期插值后的宽度再乘0.5；legacy 用相邻节点的方向之和作 tangent，up 为 binormal，normal=cross(tangent,binormal)。圆柱 radial=normalize(offset.x*normal+offset.y*binormal)，position+=radial*width。局部空间最后乘当前发射器矩阵。
- `ribbon.fx` / `vsutils.fx`：生命周期旋转采用行向量乘 MakeRotation，Rodrigues 叉积项为负。EmitRibbonUV 对 UV0/1 交换内部 UV 的两个分量。

因此目标出生处半径约为 6 * 0.5 * 0.1 * 0.5 = 0.15，原实现却使用6。新分支保留既有端点样条路径。

## 验证与仍有的差异

`reverse/verify_cylinder_ribbons.py` 在 Unicorn 中执行原始截面构造完整函数（只替换内存分配），以及原始出生宽度指令段。`reverse/evidence/cylinder-ribbon-oracle.json` 保存4组截面和9组宽度输出；不是自行生成的数学预期。`tests/cylinder-ribbon.test.cjs` 对照这些输出，并验证半径、接缝、三角形数、局部/世界变换和暂停时的尺寸稳定性。

`tests/environment_view.py` 使用真实 Qt WebGL 验证13组环境混合、遮罩通道、alpha、乘数开关和材质切换，并对目标模型启用/关闭环境层的同一 seed/time 做像素检查。输出保存为 output/environment-*-validation.json 和 output/sacrifice-*.png。

本次修复红色环境层丢失与圆柱错误拉伸，不代表完整官方逐像素一致。截图中亮核与烟雾遮挡仍有差异。条带节点发射密度仍沿用预览器固定步长，力场、长度裁剪、随机宽度、所有材质逐顶点法线及 UV 长度模式未复刻；普通条带沿长方向仍使用年龄映射。相同截图时间、相机、光照未建立官方自动化对照，官方 HDR 和场景照明仍未纳入此验证。
