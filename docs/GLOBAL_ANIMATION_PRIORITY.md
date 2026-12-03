# GLStand 与局部动画的通道优先级

2026-10-03：用户在官方编辑器观察到 `alarak_malash_storm.m3` 的 Stand 01、Stand 02 等动画仍播放 GLStand 能量罩 UV。

模型自身的 STG/STC 数据显示：GLstand_loop 为并行动画，priority=12，11 个通道；GLstand_full 同为 12。Stand/Stand 01/Stand 02/Stand 03 的 priority=3，Death 为 11。局部动画与全局动画引用相同 UV animId，但局部键保持 GLStand 末帧值。例如首个材质 emissiveLayer：全局 UV 从 `(0,0)` 在 6666 ms 内移至 `(0,8)`，各局部动画则保持 `(0,8)`。

旧 `web/animation-tracks.cjs` 找到局部通道就返回，把 GLStand 仅作为缺失通道的回退。因此全局轨道存在且时钟正确，实际却被局部静态值覆盖。

修复在当前选中组与隐式 GLStand 组内，按 animId 选择最高 STC priority 的有效通道。同优先级维持原遍历顺序；不会激活其他未选中的并行动作。共享选择函数同时供材质/粒子参数与骨骼求值使用。全局与并行时钟继续使用累计时间，并按轨道长度循环，不随 1 秒的 Stand 循环重置。

依据是原始模型数据与用户官方播放观察；此处没有新增官方动画混合器的反编译验证。同优先级混合、过渡权重、GLBirth/GLDeath 调度尚不在此次还原范围，不能宣称完整官方混合器一致。

验证：`tests/animation-tracks.test.cjs` 检查高/低/同优先级及未激活动作；`tests/global_stand_view.py` 对原始红色和创作台蓝色版本的全部 6 个动画，在 0.25、1.25、7.25 秒检查通道、UV 数值及实际上传 GPU 的 UV 矩阵。覆盖局部动画循环与 GLStand 自身循环。`--packaged` 验证 EXE 随包资源。

不需要改写两个 M3。它们使用同一查看器修复；官方截图尚未重新获取。
