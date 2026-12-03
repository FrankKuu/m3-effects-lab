# M3 地面投影（PROJ）

`sentry_purifier_energy_forcefield.m3` 的地面亮环由 `PROJ v5` 驱动。它有独立的材质引用，与球罩网格和三个 PAR_ 发射器分开。此前报告没有导出 PROJ，渲染器也没有投影绘制入口，因此即使贴图齐全仍缺失亮环。

## 原始证据

二进制 `Support64/SC2Editor_x64.exe` 的 SHA-256 为 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。以下地址为 RVA。

| 证据 | 确认的行为 |
| --- | --- |
| [1c21500](../reverse/evidence/projections-004/decompiled/1c21500.c) | type 1 采样六个盒边界并调用正交矩阵函数；type 2 走透视分支 |
| [1c1e5d0](../reverse/evidence/projections-005/decompiled/1c1e5d0.c) | 正交 XY 缩放与平移；写入对象 +0x50 的矩阵 |
| [1c21100](../reverse/evidence/projections-005/decompiled/1c21100.c) | active 动画、对象可见性与投影注册；静态位置分支 |
| [1ca6f60](../reverse/evidence/projections-003/decompiled/1ca6f60.c) | 投影变换更新 |
| [1ca7e60](../reverse/evidence/projections-003/decompiled/1ca7e60.c) | 投影绘制；上传 UV 矩阵、盒深度方向衰减平面、halfHeight/minHeight |
| [splat.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/splat.fx) | 从场景深度恢复接收点，转换到投影空间，裁剪单位盒并生成 UV |
| [common.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/common.fx) | `SplatAttenuationProjector` 距离衰减 |
| [psmaterial.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/psmaterial.fx) | 衰减乘入 alpha 后，再进行材质遮罩与混合 |

`projections-002` 的 `1ca7e47` 导出从叶函数内部开始，不作为完整函数语义的证据。后续批次使用完整函数入口。

## 样本参数与语义

| 参数 | 本样本值 | 当前解释 |
| --- | --- | --- |
| projectionType | 1 | 正交盒投影 |
| boneIndex | 4 | 投影所绑定骨骼的世界变换 |
| materialReferenceIndex | 2 | 标准材质 `10 - Default` |
| 左/右、前/后 | -5.05 / 5.05 | 骨骼空间 XY 范围 |
| 底/顶 | -1.25 / 1.25 | 骨骼空间接收深度范围 |
| attenuationPlaneDistance | 4 | 控制边界附近的衰减厚度，不是额外的 Z 偏移 |
| active | 初值 1 | 通过已有动画采样器求值 |
| splatLayer | 0 | 多投影间的排序层 |

该材质的 emissive 和 alphaMask 都引用 `Assets/Textures/AOE_SplatTerran2_Blue_Large.dds`。沿用原始标准材质的通道、倍数、遮罩和混合模式，没有按模型名称补圆环或人为增亮。

对于本地盒坐标 `(x,y,z)`：`u=(x-left)/(right-left)`，`v=1-(y-front)/(back-front)`；随后沿用材质层 UV 变换。接收点超出任一盒边界即丢弃。

以世界单位计算盒半高 `h` 和接收点距盒中心平面的距离 `d`。CPU 常量直接从二进制读出：启用阈值为 0.001，`minHeight` 分支阈值为 0.0001（不是 1），差值平方 epsilon 为 0.000001。设参数为 `a`：

```text
a >= 0.001 时：
  minHeight = h * (1 - 1/a)
  若 (h-minHeight)^2 < 0.000001，则 minHeight = h - 0.001
  opacity = saturate((h-d)/(h-minHeight))
否则不启用距离衰减；盒裁剪始终保留。
```

原始 shader 的衰减进入最终 alpha，在 alphaMask 之前。Lab 投影顶点色为白色，顶点 alpha 承载这个因子，实现相同乘法顺序。

## Lab 支持范围

勾选“地面”时，以已有预览平面 Z=-0.01 作为接收面。通过相机射线求接收点，应用骨骼逆变换、盒裁剪、UV 和高度衰减。地面现已写入深度，遮住地下几何（见 [地面遮挡](GROUND_DEPTH.md)）。绘制顺序是地面、投影、模型与原有特效，因此模型可覆盖地面投影。关闭地面不显示悬空投影；模型抬离盒与地面的相交范围时投影消失。截图/MCP 的 `ground:true` 使用同一路径，命令行可使用 `--ground`。

这只是官方深度接收算法在水平地面的特化。尚不支持透视投影、坡面或模型表面接收、含剪切的骨骼变换、静态残留、独立投影寿命及完整的投影层类别规则。现有光照、HDR/bloom 和场景后处理也尚未与引擎完全对齐。`officialParityVerified` 仍为 false。

## 验证

- [verify_projection_box.py](../reverse/verify_projection_box.py) 在 Unicorn 中执行原始 `1c1e5d0` 指令，42 个盒、168 个 UV 点，覆盖偏心和非等边投影盒；结果见 [机器码报告](../reverse/evidence/projection-box-machine-code.json)。不启动编辑器或执行 OS 导入。
- [projection_view.py](../tests/projection_view.py) 在真实 Qt WebGL 中对比同一帧有/无 PROJ 的像素，验证 active、地面开关、模型平移、抬高出界、回原点、多个动画和距离衰减。参考模型与贴图均未修改；对照仅修改内存中的解析报告。
- 高度 0、0.8 时保持完整投影；高度 1.1 衰减；高度 1.5 完全不相交；额外验证衰减参数 0.5，防止误把分支阈值写成 1。
- 源码及打包资源的报告分别写入 `output/projection-source-validation.json`、`output/projection-packaged-validation.json`。独立 EXE 冒烟测试新增 `ground_projection` 项。

这些检查验证了已实现的平面投影路径，不等于全引擎逐像素一致性验收。
