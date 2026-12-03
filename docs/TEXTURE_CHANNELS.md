# 纹理上传预乘导致发光层偏暗

2026-10-01，材质版本 `straight-texture-channels-20261001`。

## 定位结果

参考库“红黑色火焰”为 `GenericFire_Medium_Coop.m3`。三个标准材质的最终 `blendMode` 均为 1（Alpha Blend）。主火焰自发光层使用 `emisBlendType=2`（层 Add），`emisMult=3`。层 Add 与最终帧缓冲混合是两个独立阶段。

主火焰的 diffuse 和 emissive 都选用 RGB 通道；透明度由 Flame4、EnergyTileWhite 遮罩及粒子顶点 alpha 决定。官方 `psmateriallayer.fx` 先 `ChooseChannel`，再处理层 alpha 和乘加，最后 `CombineLayerColor` 的 Add 执行 `C + L.rgb * L.a`。RGB 通道选择应保留纹理原始 RGB，并将层 alpha 设为 1，不能提前乘入纹理自身 alpha。

旧加载代码使用默认 `createImageBitmap(blob)`。当前 Qt WebEngine 在这条路径上生成预乘图像：GPU 实测输入 `(240,80,20,32)`，按 RGB 采样得到 `(30,10,3)`。这会在材质公式之前压暗纹理；贴图 alpha 为零时甚至丢掉非零 RGB。旧常量颜色测试不经过图像解码，因此没有覆盖此问题。

现在创建图像时明确设置 `premultiplyAlpha:'none'` 和 `colorSpaceConversion:'none'`，使 DDS 经 PNG 传输后的通道保持独立。GPU 同一测试恢复为 `(240,80,20)`。这一修改不更改原 M3、DDS、材质倍率或混合模式，也没有增加亮度补偿。

## 验证

`tests/texture_channels_view.py` 使用真实材质加载和 WebGL 渲染，覆盖 RGB、RGBA、alpha=0 时保留 RGB，以及自发光 RGB 层 Add 后乘 3。它还渲染原始火焰模型，保存 `output/fire-fixed.png`；源版及打包版分别输出 `output/texture-channels-source-validation.json`、`output/texture-channels-packaged-validation.json`。

诊断时分别禁用黑色核心、烟雾、自发光，只用于内存报告对照，未修改参考库资产。移除黑色核心后主火焰仍偏暗，说明遮挡不能单独解释本次问题。

本次解决已实测的贴图通道损失。官方 HDR、曝光、颜色校正和完整透明排序尚未对齐，因此不声明与官方截图逐像素一致。非二次幂且开启 wrap 的纹理仍经过现有 Canvas 重采样分支，其透明 RGB 保留需单独处理；本素材所用贴图均为二次幂，不经过该分支。
