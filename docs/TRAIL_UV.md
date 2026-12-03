# 普通拖尾的纵向 UV

后续 simulation=2、cullType=1 的长度裁剪与UV归一化已补充，见 [LENGTH_TRAILS.md](LENGTH_TRAILS.md)。下文保留本次年龄拖尾修订的历史范围。

修订 `official-trail-age-uv-20261001`。参考库模型“蓝色能量发射物，六边形拖尾粒子”：`Assets/effects/protoss/mothershipcoremissile/mothershipcoremissile.m3`。

## 问题与修复

模型有三组普通粒子和一条无端点 billboard 条带。白色长亮段来自条带材质 Standard_13 的 `Grad_Rays_Blue1b_Up2.dds`：贴图顶部为白蓝亮端，底部为黑色。条带 lifespan=0.25，cullType=0；此前误将样条光束的纵向 `1-age` 用于普通拖尾，将亮端移到了最老的尾部。

现在非端点、cullType=0 的 billboard/cylinder 使用纵向 `age`。横向截面、尺寸、材质混合、颜色、寿命和发射数量不变，没有按模型名称设置特例。带端点 SRIB 的样条仍然使用 `1-age`。cullType 非0的长度模式尚未完整复刻，本次保留其原近似。

## 官方依据

二进制 SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。以下地址为 RVA。

- `1dc2580` 在对象+0x442注册字符串 `p_vGPURibbonValues`（字符串RVA `3bde058`）。
- `1c5a410` 的 `1c5a824..1c5a862` 在无端点时构建该常量：`[systemTime,-1,1,ageScale]`；随后通过 `148babfb2` 对应的参数上传。`1432d1378` 处的 float 常量为 **-1**，不能仅凭 shader 中的外层 `1-` 判断方向。
- 官方 `ribbon.fx:483`：普通条带 `internalU=1-(values.y*age+values.z)`，代入即 `age`；GPU spline 明确另用 `1-age`。
- `ribbon.fx:222` 的 EmitRibbonUV 将内部坐标 yx 交给普通 UV0/1，所以该年龄坐标对应贴图纵向 V。

`reverse/verify_trail_uv.py` 使用 Unicorn 执行原版常量设置指令块，无算术替换或调用钩子，验证三组不同时间/ageScale输入。结果见 `reverse/evidence/trail-uv-oracle.json`。

## 验证与边界

- `tests/trail-uv.test.cjs` 将原版常量结果代入官方 shader 方程，检查两种普通截面的15组年龄输入，同时确保样条分支不变。
- `tests/mothership_trail_view.py` 在真实 Qt WebGL 中以120Hz重放同一移动轨迹，截取正常UV、反向旧UV、隐藏条带三个画面。仅在测试里切换上传的UV；粒子、运动和材质完全相同。通过实际上传顶点验证出生端V=0、最老端V接近1，并通过条带的红色增量检测白色亮端回到模型附近。

这验证了参数映射和预览器回归，不是官方引擎同帧逐像素验收。HDR、粒子发射采样以及条带长度裁剪仍有既有差异。
