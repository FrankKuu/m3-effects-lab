# M3 Effects Lab

Windows 上的 M3 模型、动画与粒子预览工具。渲染器处于实验阶段，部分效果与《星际争霸 II》客户端不同。

## Windows 便携版

从仓库的 **Releases** 下载 `M3EffectsLab-Windows-x64.zip`，解压后运行 `M3EffectsLab.exe`。保留 EXE 旁的 `_internal` 文件夹。

将 `.m3` 文件从资源管理器拖入窗口，或点击 **打开模型**。工具从最近的 `Assets/Textures` 和模型所在目录查找贴图。你可以播放动画、拖动时间轴和截图。

## 参考库

[参考索引](reference-library/INDEX.md) 收录 673 个模型的相对路径、中文描述和发射器统计。[JSON 清单](reference-library/catalog.json) 另含贴图依赖。

要在工具内预览参考模型，请将本地模型和贴图放入 EXE 旁的 `reference-library`，并沿用清单中的 `Assets/...` 相对路径。工具只显示能找到本地文件的条目。也可直接打开或拖入单个模型。

## 源码运行与构建

在 Windows 上安装 Node.js 和 Python，在仓库根目录运行：

```powershell
npm ci
npm run build
python -m pip install -r requirements.txt
python -B launcher.py
```

运行 `python -B build_exe.py` 构建便携版，输出到 `dist/M3EffectsLab`。运行 `npm test` 执行曲线测试。部分 `tests` 脚本与研究文档引用本地模型、创作素材和研究记录。

## MCP

运行 `python -B launcher.py --mcp` 启动 stdio MCP。可检查模型、预览截图和修改模板参数。创建或编辑效果时，将本地 `.m3` 路径传给 `path` 参数。运行生成的 `output/endpoint.json` 含本地会话凭证。

项目代码使用 GPL-2.0-or-later。第三方组件许可见 [THIRD_PARTY.md](THIRD_PARTY.md)。
