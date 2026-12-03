# 樱花官方预览不可见：修复与证据

2026-10-02，使用官方编辑器模型预览和项目已有 Art Tools IPC。未运行游戏客户端。

## 已确认的两个问题

1. 生成器把 MAT_.flags 写成 0x18，丢失 geometryVisible（bit 31）。修复为 0x800000b8：可见、双面、不受光照、不投射/接收阴影。
2. 生成器把 emissionRate 的动画引用改成静态占位，但保留模板 STC/STS 的发射率轨道。官方对照中，仅恢复可见性仍不显示；同时恢复原发射率引用并把相应轨道所有键值改为 18/s 后可持续显示。只修改这一动画通道即可，其他静态字段无须恢复。

发射率的确切上游初始化/启用机制尚未完全还原。不能据此断言 animId=0xffffffff 一律无效：官方 0x1bdc250 附近存在直接读取静态 initValue 的分支。当前修复保留模板的通道关系，只修改对应的 SDR3 键值；不修改无关轨道。

## 原始代码证据

- `reverse/evidence/materials-current/decompiled/1c11fc0.asm`：RVA 0x1c11ff1–0x1c12008 检查材质 bit 31 和渲染上下文 bit 3，决定是否跳过可见通道。
- `reverse/verify_material_visibility.py` 在 Unicorn 中执行该段官方原始指令；结果写入 `reverse/evidence/material-visibility-machine-code.json`。仅验证入口分支，不代表整个引擎像素一致。
- Lab 现在对标准网格、粒子、条带及复合材质的标准子层执行 geometryVisible 检查。v17 之前按无此开关处理；投影仍走独立通道，不套用普通几何通道的筛选。

## 官方对照

诊断文件都位于 `output/sakura-diagnosis`，未改动参考库模板。

| 对照 | 结果 |
| --- | --- |
| stage3/template_flags：恢复模板材质 flags，保留自制 DDS | 可见粉色花瓣，排除 DDS 无法解码/路径错误作为此次主因 |
| stage4/only_visible：只改 flags | 不见花瓣 |
| stage4/tracks_visible：改 flags、恢复动画头并修改发射率轨道 | 可见花瓣 |
| stage5/rate_only：改 flags，仅恢复发射率引用并修改对应轨道 | 可见花瓣 |
| stage5/other_headers、unique_headers、interpolation_only | 未见花瓣 |

`stage4/playing.png` 与 `stage5/playing.png` 保存官方截图。stage5 的 rate_only 位于左下；三个其他变体用于隔离动画引用差异。

正式 `creations/Assets/effects/sakura_fall/sakura_fall.m3` 与已验证的 stage5/rate_only.m3 字节完全相同。

- 修复模型 SHA256：`2201b8aee92195571b93532311da96da8c45ddd09d4ccb942290570f2059bb51`
- DDS SHA256：`fb5fda9ebdff35b9ff6da7bec9998879a3766fce5229736b6caeede7a3a925ef`，修复前后不变。
- 最终独立预览会话记录：`output/sakura-diagnosis/final-session.json`。

通过的是官方编辑器 Stand 播放可见性验证。游戏内播放、随机分布、灯光、运动及逐像素一致性尚未验收。之前已导出的旧 M3 需要重新导出；原 DDS 无需更换。
