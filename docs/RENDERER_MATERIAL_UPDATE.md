# 材质渲染更新 2026-09-30

版本标识：`official-materials-20260930`。MCP/界面的状态响应包含 `materialRevision`，可确认运行的是新 bundle。

## 本次接入

网格、粒子和条带共用 `web/material-shader.cjs` 的标准材质公式，绑定代码为 `web/materials.js`，CPU 条件为 `web/material-state.cjs`。

- 漫反射、Decal、Specular、Gloss、两层自发光、两层透明遮罩、基础法线及四个法线混合槽，共13个采样槽。
- 常量颜色与纹理走相同层流水线；通道选择 → alpha 因子 → 队伍色 → RGBA反相 → RGBA乘加 → 条件Clamp → 标量Fresnel。
- `brightness` 修正为层 alpha 因子，`brightMult`/`midtoneOffset` 分别由0x40/0x80启用。补充证据位于 materials-010：注册函数1c10a50/1c10930/1c105c0及提交函数1c0dad0。
- 双自发光的直接运算/独立累积规则、双遮罩、初始化通道修正、Gloss alpha平方、最终透明度与Diffuse alpha分离。
- NormalBlending 的带符号权重及两张遮罩；SR32 引用解出动画值。
- 透明状态提升0→1/2→3、随实例透明度缩放cutout、mode6/7的RGB预乘处理。
- 网格复合材质递归展开到标准子材质，逐帧求 section alpha；粒子保留相同子材质透明度传递。
- 每层独立UV和wrap。相同图片不同wrap使用独立纹理对象，避免共享WebGL采样状态相互污染。

## 仍有限制

这次没有实现 DIS/VOL/VON/TER/CREP 的专用绘制，未支持的类型会在界面及诊断中报告。场景深度软粒子、环境层、POM、RTT、三平面、Fresnel方向变换、官方光照/HDR/雾、完整排序和绘制调度尚未还原。

队伍色使用预览器默认红色，强度指数暂为1；法线沿用DXN解码，格式选择未完全追踪。粒子光照及表面法线仍简化。非二次幂wrap纹理会重采样成二次幂以兼容WebGL1。UV旋转/图集与官方矩阵仍待逐项验收。

后端 blend factor 和 cutout 比较没有完整官方证据：使用现有常规模式映射，mode6采用Modulate预乘、mode7采用premultiplied-alpha。不能据此宣称所有混合模式完全还原。

## 验证

`tests/materials.test.cjs` 覆盖CPU参数条件、通道修正、blend提升与cutout。

`tests/material_pixels.py [EXE路径]` 创建独立M3测试文件，实际在Qt WebEngine渲染，并对中心像素与公式预期比较：RGBA/RGB、反相、brightness-alpha、乘加Clamp、双自发光累积、双遮罩cutout、Fresnel bias，共8组。记录在 `output/material-pixels-source.json` 和 `output/material-pixels-exe.json`。

`tests/render_smoke.py EXE路径` 检查打包后的网格、粒子真实截图、贴图加载与WebGL错误；`tests/mcp_integration.py EXE路径` 验证AI修改M3并重载截图及同种子重放。

这些验证用于防止实现回归，尚不属于官方编辑器画面对照验收。原版 shader 和逆向工具没有打入 EXE。
