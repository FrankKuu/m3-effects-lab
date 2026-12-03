# 蓝色 Alarak Malash Storm

创作台名称：蓝黑白的球星能量波逸散罩子。

第四版将中心蓝色旋涡改为收缩：PAR_[1]（SC2Particles_shockwave out swirl，材质 05 - Default / VortexWarp1E_Alpha）的生命周期尺寸从 `[1,5,5]` / `[3,7,7]` 改为 `[5,1,1]` / `[7,3,3]`。尺寸中点仍为 0.996，在约 0.5 秒的寿命内由大变小。保留尺寸动画头和 nullValue、发射量、寿命、随机旋转、颜色/透明度、其他粒子、条带、网格 UV 动画及第三版冰蓝点光源。此处修改真实 M3 数据，不依赖查看器特判；原有 DDS 不变。官方引擎画面需重载验证。

第三版修复闪电端点附近的红色地面光晕：原版包含 6 个 LITE v7 点光源，骨骼为 SC2Omni014–019，lightColor 初值为 `(1,5/255,5/255)`。全部改为冰蓝 `(90/255,190/255,1)`，只修改颜色初值；保留动画头、黑色 nullValue、白色 specColor、强度动画、范围、骨骼及其他数据。不需要新增 DDS。

查看器限制：`vendor/viewer/src/parsers/m3/indexentry.ts` 将 LITE 标记为 UnsupportedEntry；当前地面着色器也没有接收模型点光源。因此自渲染没有这层地面照明，第二版的截图“无红色”不能覆盖灯光检查。第三版通过独立二进制检查确认只改变 6 处灯光 RGB，并验证原有动画与贴图引用；官方画面仍需重载新版模型验证。

第二版按用户闪电参考提亮主体：蓝色从 `(38,120,255)` 改为冰蓝 `(90,190,255)`；主体两层能量材质的 emisMult 设为 2，内圈旋涡 RGB 层 brightMult 设为 4。保留独立 Alpha 遮罩、白色外环与闪电原材质，不通过增加不透明度提亮。全部仍引用已有 DDS。原始换色方案见下表。

由参考库 `alarak_malash_storm.m3` 派生，保持原网格、骨骼、3 个粒子发射器、6 条带及 6 个动画。仅修改颜色相关数据，参考库源文件不修改。重建脚本为 `tools/create_blue_storm.py`。

全部 17 个 DDS 引用都由素材库解析，没有生成或复制新 DDS。导出只产生 M3，目标游戏/模组仍需提供这些素材库贴图。

| 原 DDS | 蓝色作品处理 |
| --- | --- |
| EnergyRed、EnergyAsh2_R1_Red | 保留原图案，发光层读取红通道，使用额外常量发光层乘以蓝色 `(38,120,255)` |
| VortexWarp1E_Red | 替换为 VortexWarp1E_Alpha，并将对应粒子的生命周期 RGB 设为蓝色；保留 Alpha 和动画头 |
| Glow_Red3-b | 替换为 Glow_Blue3 |
| EnergyWave1_Red6 | 替换为 EnergyWave1_Blue6 |
| Lightning_10b_Swarm_Red | 替换为 Lightning_10b_Swarm |

前两张仍含 Red 文件名是有意保留图案，并不表示继续以红色渲染。重新着色由原生 M3 材质字段实现，没有查看器专用换色逻辑。白色外环和黑色部分保留。

`tests/blue_storm_view.py` 用同种子、时间和相机对比原版及新作品，并逐一加载 6 个动画检查 WebGL 错误。实际截图为 `output/blue-storm-red.png` 和 `output/blue-storm-blue.png`；作品目录包含缩略图、来源/成品哈希、参数变更和本地验证记录。官方编辑器尚未验证此派生版本，不宣称引擎画面一致。
