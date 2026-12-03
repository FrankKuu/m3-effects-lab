# 白紫色能量弹蓝色拖尾：顶点错位修正

目标文件 `amonshard_blue_aoe_missile.m3`，2026-10-01。原始模型和贴图没有修改。

## 原因

模型包含两个弹体网格区域（125 + 88 顶点）和两条移动拖尾。静止 Stand 下两条拖尾都没有有效线段，截图中贯穿画面的紫色长线实际是错误读取后的网格三角形。

MODL.vFlags 为 `0x1860261`，顶点缓冲共 8520 字节，213 个顶点，每顶点 **40 字节**。旧查看器固定使用 `(7 + UV数量) * 4`，对它得到 36 字节，同时把 UV0 固定读自 +24。该格式在 +24 有 BGRA 颜色，因此从第二个顶点开始，位置、权重、骨骼索引等都发生错位；第一顶点的颜色也被误读为 UV。

正确字段：position +0、weights +12、bone indices +16、normal +20、COLOR0 +24、UV0 +28、UV1 +32、tangent +36。

## 官方证据

二进制为 SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。

- `1c7ff50` 的顶点转存路径调用 `15fe020` 求 stride，调用 `15fe1a0` 建立各字段偏移。
- `15fe020` 按位累加字段字节数；bit9 / `0x200` 增加 4 字节颜色。各 UV 标志分别贡献字节数，不能先遇到 UV1 标志就停止检查 UV2/UV3。
- `15fe1a0` 跳转到 `15fd470`，建立 stride 和 23 个字段偏移，未启用字段为 -1。对目标格式，官方函数实测返回 stride=40、color=24、UV=28/32、tangent=36。
- 官方 `vsmodelvertexformat.fx` 的 `VertDecl` 把可选 COLOR0 放在 normal 与 UV 之间；`TranslateVert` 在 OpenGL 路径对颜色执行 `.zyxw`。查看器以归一化字节读取 BGRA，再交换成 RGBA，仍由材质的 vertex RGB/alpha 开关控制使用。

反编译保存在 `reverse/evidence/vertex-layout-001/`。`reverse/verify_vertex_layout.py` 执行原始两个函数，将 544 组输入的 stride 和全部 23 个偏移与实际 JavaScript 解码器逐项比较，全部一致；结果见 `reverse/evidence/vertex-layout-machine-code.json`。包括 1–4 组 UV、有/无颜色、额外尾部字段及随机位组合。随机组合仅验证布局算法，不代表所有数据类型的 WebGL 渲染都已支持。

## 修改与验证

`web/vertex-layout.cjs` 统一计算布局。模型上传、顶点属性绑定和网格发射器的顶点步长共用该结果；不按素材名称特判。没有 COLOR0 时使用白色，同时保持 GL attribute 状态稳定，避免切换模型后污染粒子绘制。新增顶点缓冲长度和区域越界检查，避免错误布局继续生成长三角形。

`tests/vertex_layout_view.py` 在实际 Qt WebGL 中验证：

- 目标模型的可见像素全部位于原始顶点独立投影的范围内，消除错误长线。
- BGRA 红/蓝颜色夹具正确交换通道；零顶点 Alpha 夹具完全不可见。夹具是 output 目录中的副本。
- 动画发生变化，重复 seek 的帧缓冲每通道误差不超过 1/255。
- 在含颜色与无颜色模型之间切换后重载正常。

该修正处理网格数据错位及顶点颜色，不声明已完成官方光照、场景合成或全部拖尾截面的逐像素一致性。
