# 地形定向粒子与红色能量罩

研究基准：SC2 Editor 5.0.15.96516。目标素材为 `alarak_coop_empower_powerup.m3`，参考库名称“红黑白的球星能量波逸散罩子”。

## 两个独立问题

该模型的顶点格式为 `0x1820261`，每顶点 36 字节，BGRA 颜色在偏移 24，UV 在偏移 28，切线在偏移 32。旧版按 32 字节读取导致拉长的竖线和球体贴图丢失，已由通用顶点布局修复处理，见 [VERTEX_LAYOUT.md](VERTEX_LAYOUT.md)。

外围红圈来自 `particleType=5` 的发射器。旧版落入相机 billboard 分支，导致红圈竖起。新增地形定向分支后，预览中的红圈沿水平面展开，旋转相机不再改变其几何朝向。

## 官方证据

- `reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/particle.fx` 第 58–70 行定义类型 5 为 `PARTICLE_TERRAIN_ORIENTED`；第 426–457 行给出几何展开和法线翻转公式。
- `reverse/evidence/particles-008/decompiled/1c986a0.c` 的 case 5 读取目标 PAR 布局的 `+0x30c/+0x310/+0x314` 方向分量并归一化；没有地形对象时使用法线 `(0,0,1)`。这是模型粒子 CPU 路径的证据，并不代表普通 GPU 粒子的完整上传流程已经恢复。

冻结社区结构表将方向前两个分量保存在 `unknown11` 的 8 字节中，第三个叫 `unknownFloat7`。解析层保留原字段，并导出组合后的 `facingDirection`。本素材的值为 `(0,0,1)`。

## 几何规则

设方向为 d，地形单位法线为 n：先计算 `u = d - dot(d,n)*n`。若 `dot(u,u) < 0.01`，使用 `(1,0,0)`；随后归一化 u，并取 `r = cross(u,n)`。将 r、u 按官方 `mul(rowVector, MakeRotation(angle,n))` 约定旋转，再乘粒子尺寸和发射器缩放，形成四边形的两个轴。

这里必须保留官方行向量旋转的方向，不能直接套用符号相反的列向量公式。朝向相机的法线翻转用于着色，不应反过来把几何改成 billboard。

## 验证与范围

`tests/terrain_particle_view.py` 在实际 Qt WebGL 中打开原始素材，检查 36 字节顶点格式、四个网格批次、存活粒子以及 WebGL 错误。隔离粒子后，从其平面正侧面观察应为零可见像素；改为旧 billboard 类型的对照仍可见。另验证相机变化、高度偏移不改变水平几何轴，动画继续变化，重复定位结果稳定。

`tests/particle-geometry.test.cjs` 验证平行方向退化处理、非平行方向投影和旋转方向。源版与打包版报告分别写入 `output/terrain-particle-source-validation.json` 和 `output/terrain-particle-packaged-validation.json`。

当前预览只提供水平面的法线，不读取 SC2 地形高度场；类型 6 的速度地形定向不在本次修复范围内。官方截图与预览的相机、背景、随机状态和动画时刻没有逐项同步，因此上述验证不等于整帧逐像素一致。
