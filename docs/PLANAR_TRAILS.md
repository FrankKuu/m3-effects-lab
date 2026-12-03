# 平面条带过宽：金黄的长尾能量光束

模型：`arbiter_purifier_coop_missile.m3`。2026-10-02 修复 type 1（PLANAR）无端点条带的绘制。参考库 M3、贴图不变。

旧分支把 size 直接当半宽，并按相机方向展开，且把零 yaw/pitch 速度指向 +X。该模型 Stand 的实际骨骼缩放为 1（初始值 0.181536 被动画覆盖），因此 size.x≈0.6 被误画为半宽 0.6；官方应为 0.6×0.5×1×0.5=0.15，即旧宽度为四倍。不能仅凭初始骨骼缩放估计播放时宽度。

## 官方证据

- `reverse/evidence/ribbon-004/decompiled/1be2100.c`：条带节点出生时快照尺寸、旋转、颜色和骨骼方向；尺寸乘 0.5 和出生时缩放。零角速度沿局部 +Z。
- `reverse/verify_billboard_section.py`：分别运行原始 `0x1c58080` 的 type 0、type 1 分支，截面都是 (0,-1)、(0,+1)，横向 UV 为 1、0。type 1 输出保存为 `reverse/evidence/planar-section-oracle.json`。
- 官方 `reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/ribbon.fx`：尺寸插值后再次乘 0.5；PLANAR 偏移为 offset.y×binormal；binormal 来自节点 up、切向和旋转，不使用相机朝向。局部空间在最终顶点阶段应用当前骨骼矩阵。

type 1 现在共用已还原的条带出生参数处理，并使用独立平面截面。现有圆柱几何与平面共享轴和颜色计算，但保留各自的截面和归一化规则。官方平面分支没有圆柱的 offset 归一化。

## 验证和范围

`tests/planar-trail.test.cjs` 对照原始截面、九组原始宽度数据，覆盖局部/世界空间、旋转以及出生后缩放不回溯改变节点。

`tests/planar_trail_view.py` 读取此真实模型提交给 WebGL 的顶点：旧半宽约 0.60，新半宽约 0.15；速度从错误的世界 +X 恢复为此骨骼对应的世界 +Y。验证相机旋转不改变平面顶点，移动发射器时宽度仍正确。截图和报告在 `output/arbiter-planar-*`。

本次解决 type 1 普通按寿命消退条带的宽度、出生运动和截面朝向，未进行官方同时间/同随机种子逐像素验收。type 1 长度裁剪、带端点平面样条及其他尚未还原的力场/噪声路径不在此次验证范围内。
