# 官方 M3 粒子实现：反编译证据与还原边界

材质研究已补充官方 CPU 路径和同版本 CASC 内的 86 个着色器源码，见 [MATERIAL_PARAMETERS.md](MATERIAL_PARAMETERS.md)。以下粒子研究结论与材质结果分别保留证据批次。

后续粒子生成与 shader 分支证据见 [蓝色信标逆向记录](PARTICLE_BEACON_REVERSE.md)，包括原始初始速度机器码的 212 组验证。下文保留早期批次的研究范围。

本次直接分析 SC2 编辑器 **5.0.15.96516** 的 `SC2Editor_x64.exe`。输入 SHA256 为 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`，ImageBase 为 `0x140000000`。下文地址均为 RVA；汇编导出显示 VA，两者相差 ImageBase。

权威批次：[batch-005 manifest](../reverse/evidence/batch-005/manifest.json)。共 264 个候选函数，全部生成伪 C、汇编与引用 JSON；含通用随机数调用者。这是围绕已有锚点的函数邻域，**不是完整引擎源码或完整调用图**。早期批次已标为 superseded。

## 目前连通到的链路

```mermaid
flowchart TD
    M[MODL 引用准备 1cbb830] -->|MODL + 0x1bc| P[PAR 引用修复 1cba750]
    P --> E[逐发射器准备 1cbce80]
    I[运行时初始化 1bdda50] --> C[分支分类 1db0980]
    C --> F[设置 runtime + 0x120 的 0x10 位]
    I --> B[Bezier 控制点预处理 1c90900]
    A[动画与缓存预处理 1bd68d0] --> B
    D[更新分派 1c96320] -->|位未设置 或 全局强制开关| CPU[CPU 模拟 1c96670]
    D -->|位已设置 且 无强制开关| L[此分支处理到期回收]
    CPU --> R[随机数状态更新 2cdd970]
    MC[模型粒子路径 1c986a0] --> LC[生命周期曲线 1c95c40]
```

图中只画已查到的关联，不用虚线把尚未恢复的加载、实例化、绘制路径假装连通。`1c94980` 已取得绘制参数相关伪 C，但其中虚函数和图形设备调用尚未解析，不能据此声称恢复了最终 shader。上游文件打开、完整 MD34/索引加载、旧版本升级路径到 MODL 准备之间也尚未全程串通。

## 已确认的行为

### 1. PAR 不是直接按文件结构读取后交给渲染器

[PAR 引用修复伪 C](../reverse/evidence/batch-005/decompiled/1cba750.c) 与 [汇编](../reverse/evidence/batch-005/decompiled/1cba750.asm) 表明：

- 读取 12 字节 reference 的 count 和 block index，检查 index 范围。
- index table 每项 16 字节；要求 tag 整数 `0x5041525f`、version `0x18`，PAR 步长 `0x5d8`（1496 字节）。不要把此 tag 整数的文本方向误当磁盘字节序。
- block offset 用 `0x7fffffff` 掩码，分别检查块跨度和本次 reference 的跨度是否在整个缓冲区内。
- reference 的 +4 处被原地改为 64 位内存指针；索引项 offset 的最高位标记已处理。
- 对首次处理的元素调用 `1cbce80`，空 reference 被清零。

[MODL 函数](../reverse/evidence/batch-005/decompiled/1cbb830.c) 从 `MODL+0x1bc` 调用它，偏移与 community MODL v29 布局吻合。这里仅证明所见内部 PAR v24 路径，不能推断磁盘上的其他 PAR 版本全被拒绝，也没有把 runtime 缓存结构误认成 PAR 文件结构。

### 2. 分支分类确实依赖字段值和标志

[1db0980 原始汇编](../reverse/evidence/batch-005/decompiled/1db0980.asm) 的低 8 位返回值等价于以下条件同时满足：

| PAR v24 偏移 | 条件 | 名称/证据边界 |
|---|---|---|
| `0x174` | 读取 **32 位** 且等于 0 | schema 在此起始字段是 16 位 filler，不能据此编造这个 32 位读的单一名称 |
| `0x4d0` | `(flags & 0x90480003) == 0` | 原始代码分别测试 `0x10480003` 和 bit31 |
| `0x304` | 类型不为 5、6 | community 名称 particleType |
| `0x560` | 严格小于 epsilon | community 名称 windMultiplier |
| `0xac` | 严格小于 epsilon | community 名称 killSphere |
| `0x17c` | 严格小于 epsilon | community 名称 noiseAmplitude |

常量 epsilon 来自 RVA `0x32cebf8`，float32 精确值为 **0.0010000000474974513**。不是与零比较，也不是绝对值比较；NaN 不通过这些比较。

[初始化](../reverse/evidence/batch-005/decompiled/1bdda50.c) 在分类通过时设置 `runtime+0x120` 的 `0x10` 位。[分派](../reverse/evidence/batch-005/decompiled/1c96320.c) 在该位未设置、或全局 byte（RVA `0x8b8e991`）非零时调用 `1c96670`；另一分支在此函数内处理到期回收。这支持“可走替代更新路径”的解释，早期批次尚未取得 GPU shader；后续已提取官方 particle.fx，并将选项设置函数与源码分支对齐，详见上述补充记录。

Ghidra 将分类函数返回值推断成 longlong，并显示未定义高位；调用者实际检查 AL。不能把这种伪 C 类型推断复制进参数文档当作 ABI 事实。

### 3. Bezier 中间值需要转换

[1c90900](../reverse/evidence/batch-005/decompiled/1c90900.c) 将中间值 B 转换为控制点：

```text
q = 1 - m
Bcontrol = ((B - q*q*A) - m*m*C) / ((q+q)*m)
```

此函数没有把 m 限制到安全区间；精确浮点复现也需保留计算顺序。`1bdda50` 和 `1bd68d0` 中，旋转、颜色预处理可使用 sizeAnimationMiddle（PAR+0xbc），不能只按字段名称改成各自 middle。

[1c95c40](../reverse/evidence/batch-005/decompiled/1c95c40.c) 提供 0–4 五种生命周期求值分支；模式 4 只对后段归一化参数做局部限制，不能概括为所有模式的 t 一律 clamp。尚未对全部曲线模式做机器码模拟测试。

### 4. 已恢复底层随机数的一步更新

[2cdd970 汇编](../reverse/evidence/batch-005/decompiled/2cdd970.asm) 使用 8 字节状态：32 位累加器和包含 4 个表偏移的 32 位字。表在 RVA `0x445cf60`。

按高字节到低字节，每个偏移更新分别是：减 4/12/24/28，不足时加 184/200/212/216。有效对齐偏移下相当于周期 188/212/236/244 字节的回绕。读到的四个 uint32 分别左旋 1/2/3/0 位，异或后加到累加器，按 uint32 回绕；写回两个状态字。

[整数区间映射 2cdde70](../reverse/evidence/batch-005/decompiled/2cdde70.c)：

```text
min + high32(uint32(random) * uint32(max - min))
```

[浮点区间映射 2cddeb0](../reverse/evidence/batch-005/decompiled/2cddeb0.asm)：

```text
u = bitcast_float32((random & 0x7fffff) | 0x3f800000) - 1
result = min + (max - min) * u
```

是位重解释，不是整数转浮点。u 位于 [0,1)，最终区间映射仍会受 float32 舍入影响。**尚未恢复完整种子初始化、每个发射器/线程的状态归属和采样调用顺序**。因此目前不把新 PRNG 强行替换到预览器：只替换算法不能获得官方逐粒子一致。

## 如何验证，而不只相信伪 C

[verify_machine_code.py](../reverse/verify_machine_code.py) 先校验编辑器 SHA256，再把分类函数、随机数函数及它们所需常量页加载到 Unicorn x64 模拟器。模拟内存独立，没有调用操作系统导入，也没有启动或附加游戏/编辑器进程。

[本次报告](../reverse/evidence/machine-code-verification.json)：

- 分类：66 组测试，包括所有 32 个 flag 位、类型 5/6、32 位零字段、阈值两侧与精确阈值、负数、无穷和 NaN。
- 随机数：32 组有效合成初始状态，各连续运行 128 步，共 4096 步；返回值和写回的两个状态字都一致。
- 6 项工具测试验证函数片段合并、完整叶函数分支、导出/查询约束和 MCP 实际往返。

模拟通过证明这些具体逻辑的转写与该版本机器指令一致，不证明引擎的采样时序或最终像素一致。测试初始状态是合成的有效状态，不是假称捕获的引擎种子。

## 下一步应按依赖顺序追踪

1. **读取与实例化**：从 `1cbb830` 向上找 MD34/索引解析及版本转换，从 `1cbce80` 向下追嵌套引用，再连接到 `1bdda50` 的实际创建调用者。
2. **生成与采样**：从初始化和更新调用者恢复 spawn 数量、发射区域、种子来源、状态归属与随机调用顺序。
3. **运行时结构与积分**：给 `1c96670`/`1bd68d0` 的字段建立读写表，区分 serialized PAR、动画缓存和每粒子状态，再拆出可机器码验证的最小函数。
4. **真正绘制**：跟进 `1c94980` 及其虚表、材质与混合状态，定位 shader 选择和常量布局，再对应 shader 字节码；包括普通粒子和模型粒子的区别。
5. **接入 Lab**：按上述证据替换计算模块，保留按 binary/static/emulated/visual 分级的说明；最后用编辑器模型预览截图验收。

机器可读的本轮结论见 [findings.json](../reverse/evidence/findings.json)，工具与 AI 查询方法见 [reverse/README.md](../reverse/README.md)。本次没有改动或重打包预览器 EXE，`officialParityVerified` 仍为 false。
