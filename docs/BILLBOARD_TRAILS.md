# 白紫色能量弹：紫色拖尾横向展开

后续纵向UV修正见 [TRAIL_UV.md](TRAIL_UV.md)：普通 cullType=0 拖尾使用 age，不能复用样条的 1-age。

素材：`Assets/effects/protoss/amonshard_blue_aoe_missile/amonshard_blue_aoe_missile.m3`，参考库“白紫色能量弹蓝色拖尾”。修订：`official-billboard-trails-20261001`。

## 定位

该模型没有 PAR_，包含两条无端点 RIB_：RIB0 是 type2 圆柱，材质 Material #30；RIB1 是 type0 billboard，材质 wewe，使用 Plasma_Bolt1_Purple.dds。两条的初始 speed 都为0，移动模型才会形成拖尾。静态截图不能覆盖这个问题。

在完全相同的移动轨迹、动画时间、相机下，两条的中心线均沿模型移动方向。旧 type0 分支把 size 直接作为半宽，而且不计算骨骼缩放。紫色条带的初始 size=0.5、骨骼缩放=1，旧半宽0.5，官方出生打包及 shader 两次乘0.5后的半宽为0.125。四倍宽度把纹理横向展开，视觉上像朝另一个方向拖出。圆柱分支已修正，平面分支仍旧，导致两条表现不一致。

## 官方依据与实现

SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`；地址为 RVA。

- `1be2100`：无端点条带共用出生流程；size 写入节点前乘0.5和出生骨骼最大轴长。局部空间先用缩放1，最后在 shader 应用发射器变换。type0 的 rotation 三个值清零。速度由 yaw/pitch 旋转矩阵第三轴得到；零角为局部+Z，之前平面分支误用+X。这对当前 speed=0 的素材不是根因，但共用出生流程同时纠正了有速度的条带。
- `1c58080`：type0 的固定截面为 (0,-1)、(0,+1)，对应横向UV为1、0。`reverse/verify_billboard_section.py` 直接执行原始函数，只替换内存分配；结果保存在 `reverse/evidence/billboard-section-oracle.json`。该分支不写调用方的截面计数，验证时显式预置2。
- `ribbon.fx`：宽度插值后再乘0.5；legacy 切向由相邻两段方向相加，端点用单侧方向。billboard 的侧轴为 cross(-cameraDirection,tangent)。局部空间先逆变换相机方向，再构造截面并转换回世界空间。
- `EmitRibbonUV`：UV0/1 输出内部坐标 yx。横截面和UV的对应按原始函数构造，不能独立随意翻转截面或贴图。

type0 和 type2 现在共用出生参数快照，保留各自的截面绘制。带 SRIB 端点的样条仍使用原来的专门路径。现有 world-space 节点不会因后续骨骼缩放或相机旋转而被移动。诊断接口补充 size、birthSize、emitterScale、origin、velocity，并将局部空间条带中心线转换为世界坐标。

## 验证

`tests/billboard-trail.test.cjs` 对照原始截面输出、9组原始宽度结果、5组原始方向矩阵，并检查局部/世界空间和退化相机方向。

`tests/billboard_trail_view.py` 在 Qt WebGL 的测试页面控制 RAF 时钟，以120Hz重放相同的60步移动。它读取实际提交给 WebGL 的顶点数组，验证紫色拖尾出生截面半宽0.125、截面中心与发射点一致、截面垂直于中心线；暂停后转动相机，世界中心线保持不变。测试时钟仅存在于测试页面，不改变产品计时。结果和截图为 `output/amonshard-trail-*-validation.json`、`output/amonshard-trail-*.png`。

本次验证是官方参数公式及预览器回归，不是官方引擎同帧逐像素对照。完整力场、长度裁剪和所有沿长方向UV模式尚未完成；普通条带沿长坐标仍采用现有年龄映射。相机恰好平行于切线时使用官方 legacy 的安全侧轴回退。HDR与光照亮度差异不在本次修复范围内。
