# Stand 01 拖尾过淡：透明混合前的颜色截断

复现：`Assets/effects/protoss/adept_missile/adept_missile.m3`，参考库“蓝色的小型椭圆发射物带有拖尾”，Stand 01（序列索引1），移动模型。材质修订：`translucent-emissive-radiance-20261001`。

## 定位与证据

模型只有一条 type0 RIB，引用 composite，再引用标准材质 `14 - Default`。其 blendMode=1、emisMult=3，常量发光颜色为 (84,178,250)/255，两个透明度层分别为 PlasmaField1_White 和 grad2b_BlueSlash6。几何、复合材质 alpha=1、顶点 alpha 最大值约0.988都正常。关闭任一遮罩会扩大可见区域，但删除遮罩并非正确修复。

官方 `reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/psmaterial.fx`：

- 自发光层先累积，再乘 `p_fEmissiveMultiplier`，最后加到 cFinal.rgb（约250–276行）。这允许输出 RGB 超过1。
- 顶点 alpha、材质 alpha 及两层 alphaMask 生成最终透明度（约350–395行）。
- 只有 `b_iClampOutput` 启用才显式截断最终颜色（约432行）。目标没有启用该标志。

Lab 的 WebGL RGBA8 目标在固定管线混合前将 fragment RGB 截到0..1。旧 `SRC_ALPHA` 混合导致公式变成 `clamp(C)*alpha`，而非材质期望的 `C*alpha`。自发光超过1的绿色、蓝色因此丢失，细丝变淡且发白。

真实材质 GPU 测试：同目标发光常量，emisMult=3、alpha=32/255、普通透明混合。正确单层结果约 (39,77,107)，旧版为 (39,42,45)。原始结果保存在 `output/emissive-alpha-baseline.json`。

## 修复

在运行时 mode1（普通透明）和 mode3（带 alpha 的加色）中，将 RGB 的源 alpha 因子移入 fragment shader，再将 GPU 的 RGB 源因子设为 ONE。目标因子不变。使用 blendFuncSeparate 保留 alpha 通道原有混合等式。

普通透明：`out = C*a + dst*(1-a)`；alpha加色：`out = C*a + dst`。现在先计算 C*a，再进入 RGBA8 输出转换。alpha 因子仍限制到0..1，与归一化目标原有行为一致。材质显式 ClampOutput 仍先执行；mode2、4、5、6、7仍使用既有独立规则。每次绑定都更新开关，避免材质之间状态泄漏。

这只是将现有混合等式中源 alpha 的乘法提前，不改变 M3 强度、贴图、两层遮罩、轨迹或宽度。纹理上传保持非预乘，不能将 DDS 在上传时先乘 alpha：M3 能独立选择 RGB 和 alpha 通道。

## 验证和边界

- `tests/emissive_alpha_view.py`：真实标准材质、普通透明/alpha加色、强度1/3、透明度0/32/255、显式输出Clamp，共10个像素用例。
- `tests/adept_trail_view.py`：固定 RAF 时钟，重放 Stand 01 的60步运动。暂停后分别渲染新混合、旧混合和隐藏条带；几何、地面及弹头保持一致。检查新增亮度来自原始 emisMult=3，未改材质。测试相机下蓝通道净贡献由136927变为564225（量化与遮罩造成比值不恰好为3，不能把这个比值当强度参数）。
- alpha 小于1的高亮像素已恢复其颜色和贡献。仍使用归一化帧缓冲，未加入完整浮点HDR累积、bloom、曝光、色调映射、官方光照。因此不声明与官方同帧逐像素一致；多层高亮先饱和再被后续透明面覆盖的情况仍需要完整HDR管线。
