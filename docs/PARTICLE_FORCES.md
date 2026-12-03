# 粒子球形径向力场

本次修复对象：参考库“蓝色粒子吸收” `psioniclashchargeup.m3`。
它的 PAR_ 初速度为 0，particleType=1（沿速度定向），localForceChannels=256。
FOR_ v1 指定同一通道，type=1、shape=0、strength=-11、width=11.11、flags=1。
旧预览器遗漏了 FOR_，导致粒子不动，沿速度生成的两个绘制轴都为零；纹理加载成功也无法显示。

## 官方证据

目标：SC2Editor_x64.exe build 96516，SHA256
`52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。

- `1cc9070` 的 FOR_ 分支调用 `1cc52c0` 转换旧版本。v1 保留字段并执行 `flags |= 0x18`；v2 原样复制。证据：`reverse/evidence/forces-006` 和 `forces-007`。
- `1c91400` 检查 flags bit 8，随后跳转 `1c6c850`。这是粒子应用开关；不能把 v1 文件的原始 flags 直接当运行时 flags。
- `1c6e290` 按通道位交集选择非零强度力场，最多 8 个；本地力场先于外部世界查询。缓存中心来自力场骨骼平移。
- `1c90be0` 将本地模拟粒子的力场中心乘以发射器逆矩阵；径向力缓存中的半径仍为标量。
- `1c96670` 在阻力和位置积分之前累加力场加速度。
- `1c6c850` 球形径向分支：令 `delta=position-center`，`d=length(delta)`。有界场在 `d>width` 或 `d<=0` 时不产生加速度。方向为 `delta/d`，乘以 strength 和 inverseMass；flags bit 1 再乘 `(1-d/width)`。负 strength 吸引，正值排斥。bit 4 取消半径边界判断，并不取消衰减。

## 实现与核验

`app/m3file.py` 暴露 forces，并保留 sourceVersion/sourceFlags，按官方规则升级运行时 flags。
`web/particle-forces.cjs` 实现无高度梯度的球形径向分支。
`web/effects.js` 解析动画值、通道和模拟坐标，先累加力场再调用原有阻力积分。
未对零速度人为添加速度，也未修改 M3、贴图、材质亮度或 tailAxes。

运行 `reverse/verify_radial_force.py` 可执行原始 EXE 指令（Unicorn，合成运行时缓存），包括 5 组 v1 标志升级和 86 组粒子力场调用。
`tests/particle-forces.test.cjs` 将渲染器计算与原始指令输出比较，覆盖质量、正负强度、中心偏移、边界、开关和距离衰减。
`tests/psionic_force_view.py` 在 Qt WebGL 中加载原模型，检查可见蓝色像素、实际绘制轴、向内速度以及模型平移后的本地力场中心。
支持 `--packaged` 核验 EXE 打包资源。

## 验证边界

不宣称已经还原所有 FOR_：非球形、方向场、阻尼场、涡旋、高度梯度和外部世界力场尚未实现。
非单位骨骼缩放下的力场尺寸更新尚未完成核验；当前直接求值 width 动画。
本模型的球形发射区 cutout 尚沿用旧实现，出生点分布仍需单独还原；本次修复的是零速度导致完全不可见。
原版无界径向场在精确中心可能产生非有限数，预览器对此返回零增量以防污染整场模拟。
完整官方画面对照尚未验收。

取证批次 forces-002/003/004/005 包含搜索时的候选函数，不是力场语义证据；forces-004 导出结束时缺少 scope，未生成 index，不应当作成功批次使用。
