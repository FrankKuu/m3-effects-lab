# 标准特效材质的绘制优先级

## 问题与修复

`aiur_voidtendril_voidzone_missile_impact.m3`（紫黑色的烟雾爆炸）在 Birth 的 0.36 秒已有全部 11 个发射器的存活粒子，但旧查看器按 PAR 文件顺序提交。亮环、放射光线先画，随后大面积透明烟雾覆盖它们。

查看器将单个模型的标准透明网格、粒子及条带材质 pass 收集到队列，按 `MAT.priority` 的 float32 值升序提交。复合材质先拆分成标准子材质 pass，再分别按各自优先级排序。相同优先级保留原提交顺序；模拟、随机数、发射器索引不变。各 pass 保留自己的透明系数和法线。不透明网格先绘制并写深度，位移仍使用独立的既有 pass。

本次没有修改模型、贴图、Add 公式、发光倍率或后处理曝光。

## 官方二进制证据

版本：SC2Editor 5.0.15.96516，ImageBase `0x140000000`。
SHA256：`52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。下面均为 RVA。

1. [`1c11fc0`](../reverse/evidence/materials-005/decompiled/1c11fc0.c)：`1c121e7` 读取 MAT 序列化偏移 `0x18` 的有符号整型 priority，`1c121fb` 附近转换为 float；运行时上下文允许覆盖此值。
2. [`1c10030`](../reverse/evidence/materials-005/decompiled/1c10030.c)：把 priority 写入提交记录的 `+0x2c`。
3. [`1adb9c0`](../reverse/evidence/material-priority-002/decompiled/1adb9c0.c)：分配 `0x70` 字节记录，同时向分组队列写入 `{recordIndex, workerIndex}`。这与比较器的索引解引用方式一致。
4. [`1b6eb50`](../reverse/evidence/material-priority-002/decompiled/1b6eb50.c)：在 `+0x28`、`+0x30`、对象虚函数 `+0x58` 返回值相同的情况下，比较两条记录 `+0x2c`，较小返回 -1，较大返回 +1；随后比较 `+0x34` 并进入其他平局处理。因此 priority 不是跨整个场景的首要排序键。
5. [`1b69720`](../reverse/evidence/material-priority-003/decompiled/1b69720.c) 将 `1b6eb50` 传给 [`1c5b190`](../reverse/evidence/material-priority-004/decompiled/1c5b190.c)，后者把回调保存于上下文 `+0x108`。
6. [`1b68440`](../reverse/evidence/material-priority-008/decompiled/1b68440.c) 对分组队列调用 [`1b67de0`](../reverse/evidence/material-priority-009/decompiled/1b67de0.c)，传入该回调。后者使用最大堆排序，将最大的元素移到数组尾端，最终得到升序数组。
7. [`1b6a400`](../reverse/evidence/material-priority-005/decompiled/1b6a400.c) 从索引 0 开始递增遍历队列，调用对象虚函数 `+0x20` 提交绘制。与升序排序组合，确认较低 priority 先绘制。

另有 [`1b6ecf0`](../reverse/evidence/material-priority-002/decompiled/1b6ecf0.c) 的反向比较路径；不能把本结论泛化为所有渲染 pass 都使用同一种顺序。当前实现采用上面的常规路径。所有已完成 Ghidra 批次均保留 manifest、C、汇编和导出索引；`material-priority-001` 因早期 manifest 缺少 scope 导出不完整，不作为必要证据。

## 此模型中的顺序

| 发射器 | 标准材质 | priority |
|---|---|---:|
| 5、6、7 | 碎块、Smoke_Dusk_Particle、Fire | 0 |
| 9、10 | Smoke | 2 |
| 8 | Stardust | 3 |
| 3、4 | 222ww、222ttt | 16 |
| 0 | 07 - Default | 54 |
| 2 | jjj2222 | 100 |

发射器 1 属于位移材质，留在独立位移流程。`window.lab.diagnostics().effectDrawOrder` 返回实际标准特效 pass 顺序和透明系数。

## 验证和边界

`tests/material_priority_view.py` 使用真实 Qt WebGL，在相同相机、种子和时间下比较禁用 priority 与原生 priority 的图像，确认亮环恢复且 11 个发射器全部存活。另外验证所有 priority 同减 200 后图像不变，以及故意逆序的复合子材质正确排序、零透明子层不污染画面。支持 `--packaged` 验证打包资源。

这不是官方全场景队列的完整复刻：目前合并了单个模型的标准透明网格与特效；距离键、特殊实例分组、平局时官方对象键仍未完全映射。当前同优先级稳定排序是查看器策略，不宣称等同于官方平局规则。

此模型还有独立差异：type 9 pinned 粒子仍回退为 billboard、环境材质层和部分 UV 来源未支持、碎块碰撞及引擎灯光/HDR 未复刻。因此亮环恢复不代表已经达到官方像素级一致。

## 火球球心被遮挡：网格与粒子合并排序（2026-10-01）

`ravager_artillery_missile_upgrade.m3` 的球心包含两个透明网格批次，材质 priority 分别为 2、10；外围火焰粒子为 0，火星为 1，条带复合子材质为 10。
旧实现即使分别排序网格和特效，也总是先画全部网格，然后覆盖上火焰，破坏了这些材质之间的优先级关系。

`MaterialRenderer.transparentPasses()` 将透明网格批次加入 Effects 的标准透明队列；`M3ModelInstance.renderBatches()` 可以单独提交批次并重新绑定网格 shader、骨骼纹理、顶点与索引缓冲。返回粒子绘制时也重新使用粒子 shader，避免状态串扰。
`diagnostics().transparentDrawOrder` 包含实际标准透明提交顺序；原有 `effectDrawOrder` 保持只列粒子/条带的含义。

`tests/fireball_priority_view.py` 在真实 Qt WebGL 中验证：

- 原始材质顺序为火焰0 → 火星1 → 球心网格2 → 外壳网格10 → 条带10。
- 同样相机、0.6秒、同一种子，修复前亮球心像素计数479，修复后8391；仅网格参考为8471。
- 只在测试报告中将火焰 priority 改为100，球心亮像素回落到501，重现遮挡，同时覆盖网格后继续绘制粒子的 shader 切换路径。
- 全部材质 priority 同减200，输出像素保持一致。

没有改写参考模型、纹理、材质发光、粒子尺寸、发射率或力场。以上验证确认排序缺陷及其修复，不代表该模型其他光照、UV、粒子分布已经与官方逐像素一致。
