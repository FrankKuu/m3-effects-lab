# M3 Effects Lab 0.1 验收记录

日期：2026-09-29。平台：本机 Windows 11 x64，Qt/PySide6 6.10.1，PyInstaller 6.22.3。以下证明本地程序能够运行和形成真实文件/图像闭环，不证明已经完整复刻 SC2。

## 已通过

| 检查 | 实际结果 |
|---|---|
| 前端编译 | webpack 成功，EXE 无需安装 Node |
| 曲线与运动 | 五种生命周期曲线、Bezier 中间值、保持区间、阻力上限、积分及固定随机序列通过 |
| 文件读写 | 7 项 Python 测试通过；覆盖四个真实样本、版本偏移、RGBA/BGRA、保留无关字节、非法输入和输出目录边界 |
| 打包版网格 | EXE 从自身 `_internal/examples` 加载 WhiteBox；1 个网格批次，89517 个亮度阈值以上像素，WebGL 错误码 0 |
| 打包版粒子 | EXE 加载 cast 样本，在 0.4 秒显示粒子；9763 个亮度阈值以上像素，纹理齐全，WebGL 错误码 0；已人工查看截图 |
| MCP | initialize、11 个工具发现、参数读取、生成 M3、材质修改、重新加载、相机设置、实际 PNG image 返回均通过 |
| 时间采样 | 新生成文件在 0.25、0.75、1.25 秒返回有效画面，对应 8、17、17 个存活粒子 |
| 确定性 | 同一 M3、时间 1.25 秒、种子 765 和相机的两次 PNG 字节完全一致 |

重复图像 SHA-256：`98c23e372c15894c7711aaf25ae4541b8b29e8ac6034fd166f24cd91dfb0c2e2`。

EXE SHA-256：`952337d2c1c745e368f73f05d729b0b426b8bd39c7a9c84ba182abdb042f2862`。

详细结果：[模型与粒子](../output/render-exe-validation.json)、[MCP 闭环](../output/mcp-exe-validation.json)、[文件哈希](../output/artifact-hashes.json)。源码版早期 MCP 测试记录也保留，但最终结论以打包版结果为准。

## 复现命令

在项目根目录执行：

```powershell
node tests/curves.test.cjs
python -B -m unittest discover -s tests -p "test_*.py" -v
python -B tests/render_smoke.py dist/M3EffectsLab/M3EffectsLab.exe
python -B tests/mcp_integration.py dist/M3EffectsLab/M3EffectsLab.exe
```

运行 EXE 不需要 Python；上述自动验收脚本需要 Python 和 Pillow。便携包约 672 MiB，须保留整个 `dist/M3EffectsLab` 目录。没有在另一台全新 Windows 机器上测试。

MCP 配置文件已提供，协议及 EXE 入口已经实测。按照用户限定的写入范围，没有修改目录外 AI 客户端的全局配置；使用时需将 `mcp-config.json` 导入支持 stdio MCP 的客户端。

## 尚未达到的验收

- 尚无同条件 SC2 编辑器/客户端对照图，所以所有结果都标记 `officialParityVerified=false`。
- RIB_ 仅基础连续段，端点条带、圆柱条带等不完整；未开启的条带不会为了展示而被强行开启。
- 完整材质 shader、软粒子、噪声、力场、场景碰撞、模型粒子、复杂发射形状、部分父级/时间标志尚未复现。
- 可以修改模板已有发射器和材质；不支持从零任意增加发射器、纹理资源和动画通道。静态覆盖动画属性会解除该属性的动画引用。
- 自动图像测试验证“可见”和“可复现”，没有验证“符合任意自然语言描述或参考图”。

## 下一阶段的验收顺序

1. 固定客户端版本、纹理、动画、相机与环境，建立官方对照样本和多时刻截图。随机效果比较统计分布和运动范围，不先要求逐粒子一致。
2. 每个样本只改变一个参数；优先核对颜色/Alpha、尺寸曲线、方向与空间、发射数量、图集和混合。证据不足的字段继续标为未验证。
3. 依据样本补齐端点 RIB_、GPU shader、噪声/力场及碰撞，并给每项功能保留差异记录。
4. 在已验证行为范围内扩展 M3 结构写入和动画通道编辑，加入自然语言/参考图生成任务集，用实际渲染图迭代并最终回到官方编辑器验收。

![打包版实际界面](../output/validated-interface.png)
