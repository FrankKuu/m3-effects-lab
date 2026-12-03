# 官方编辑器渲染对照

当前 Lab 的 WebGL / 粒子渲染是社区模型解析器加自行实现的模拟，并非官方渲染器。官方对照使用已安装的 `Support64/SC2Editor_x64.exe` 的模型/过场动画预览，不运行游戏客户端。

## 使用

1. 在 Lab 打开参考库或本地 M3，选择动画。
2. 点击画面上方“官方编辑器预览”。编辑器未启动时自动启动；已启动时替换当前预览场景。请勿在此预览窗口编辑需要保存的过场动画。
3. 在编辑器中调整视角、播放/暂停，确认模型显示正确。
4. 回到 Lab 点击“抓取对照图”。界面并排显示两张实际截图；Lab 暂停，编辑器保持其当前播放状态。

创作台作品点击“官方编辑器预览”时，会先同步该 M3 引用的作品 DDS 到 `D:\StarCraft II\Mods\TestModelAndText.SC2Mod\Assets\Textures`，参考库 DDS 不重复复制。默认目录不存在时弹出填写/浏览框，选择已存在的模组 Textures 目录；成功后记住选择。目录和文件名称匹配不区分大小写，保留 `Assets/Textures/` 下的相对子目录。相同内容直接复用，不同内容先备份到 Lab 的 `output/editor-texture-backups`，然后原子替换并校验 SHA256。取消、缺少源贴图或同步失败会中止本次官方预览。

同步记录为 `output/editor-texture-sync.json`，记住的目录位于 `output/editor-texture-settings.json`。该同步是桌面按钮流程；MCP 的 `open_editor_preview` 不会弹目录对话框或自动复制。复制成功仅证明目标磁盘文件正确，编辑器还必须加载包含该资源的模组/依赖；它不自动加载模组或刷新编辑器资源缓存。

编辑器窗口会保留，退出 Lab 不关闭编辑器。要修改安装位置，可在 EXE 同目录（源码模式为项目根目录）新建 `editor-preview.json`：

```json
{"executable":"E:\\StarCraft II\\Support64\\SC2Editor_x64.exe"}
```

每次打开会在 `output/editor-时间戳/` 写入临时 SC2Cutscene 和 session.json；截图保存官方原始 JPEG、转换 PNG、官方相机文件和元数据。加载的是原 M3，没有改写源模型或贴图。实际官方图片可包含编辑器默认地面、灯光、辅助标记。

## MCP

原有配置无需变化，新增四个工具：

- `get_editor_status`：检查安装、连接及当前会话。
- `open_editor_preview(path, sequence=0)`：把模型与动画送入官方编辑器。
- `render_editor_preview()`：取得编辑器当前图像、相机文本与会话信息。
- `capture_editor_comparison()`：要求 Lab 与会话记录使用同一模型/动画，返回官方图像（第一张）和 Lab 图像（第二张）。

AI 应先 `open_model`，再以相同 path/sequence 调用 `open_editor_preview`，随后请求对照。图片内容通过 MCP 直接返回。修改 M3 后必须重新打开官方预览；模型 SHA256 不符时拒绝截图。

## 尚未验收的条件

`officialFrameCaptured=true` 仅表示官方编辑器确实生成了图像。`officialParityVerified` 仍为 false。

- 动画序列会写入官方 Cutscene，但当前时间、循环、随机种子、灯光及相机未自动与 Lab 同步。
- 官方通道只提供命令消费信号，没有模型加载成功回执。必须看图确认；用户手动切换编辑器场景后，需重新打开 Lab 的官方预览。
- session 中的纹理路径和哈希是按 Lab 两候选规则找到的文件。官方编辑器使用自己的资源解析规则，尚无法证明其实际使用同一文件；不能据此宣称贴图或画面一致。
- 原生 JPEG 有压缩损失，转换 PNG 不恢复损失；现阶段适合人工/AI 视觉对照，不宜直接作像素级误差阈值验收。
- 同一桌面只操作一个官方编辑器预览通道；Lab 请求串行化。避免其他 Art Tools 同时发送预览命令。

## 协议证据（2026-09-30）

官方脚本 `SC2ArtTools_Decrypted_Source/SC2ArtTools_Export.ms` 的 PreviewModel 使用 `-product SC2 -previewer`，SetCutsceneData 调用 `Star2ExporterLib.SetDataForPreviewer`。SavePreviewCutscene 提供了此处采用的 XML actor / animation 结构。

`Star2Exporter.dlt`（ImageBase 0x180000000）：

- RVA 0x10F0：创建 512 字节、名称为产品名加 ` Editor File` 的共享映射。
- RVA 0x12D0：序列化标记 0x33、uint32 命令、两个路径字符串和 uint32 标志。
- RVA 0xDD230：加载/追加预览，命令 2/3。
- RVA 0xDCD30：命令 6 截图；编辑器按 JPEG 输出并替换扩展名。
- RVA 0xDCFB0：命令 7 导出 Star2Camera 文本。

SC2Editor 5.0.15.96516（ImageBase 0x140000000），RVA 0x232FC0 创建同名映射；0x233100 读取上述消息；0x2333F0 检查 0x33。固定容量路径采用 NUL 结尾 UTF-8，而非 uint16 长度前缀。程序先写消息体、最后发布标记，只打开已存在的映射。消费标记不等同于业务成功：截图必须检查新文件可完整解码，相机文件必须等待写入完成。

已以参考库 AIBeaconAssault 的 Stand 动画通过真实编辑器验证截图和相机导出，确认顶部标记、光柱及底部光斑存在。此证据只验证原生对照通道，不验证 Lab 粒子计算的正确性。
