# REGN v5 UV 解码：紫色的光圈

2026-10-01，样本 `Assets/effects/neutral/aiur_voidtendril_voidzone_missile_cursor_effect/aiur_voidtendril_voidzone_missile_cursor_effect.m3`。

## 根因与修复

该模型的唯一网格区域是 REGN v5，62 个顶点、180 个三角形索引，顶点格式 `0x1820061`。区域偏移 `+0x28/+0x2c` 两个 float 分别为 `uvwMult/uvwOffset`，均为 `0.5083333253860474`。UV 原始 short 的范围约为 -32767 到 +32767。

旧解析器把这 8 字节当作 unknown5 跳过；顶点着色器对所有 UV 固定除 2048。这把约一个纹理周期错误展开为几十个周期，经材质 tiling 后形成密集网格条纹。

现在解析器保留两项参数，按 region 在 draw 前上传。v5 的四组 UV 使用 signed-normalized short 输入，再乘区域 range 并加 offset，然后才执行材质层 UV 矩阵。具体 WebGL 实现为 `max(raw / 32767, -1) * uvwMult + uvwOffset`。REGN v3/v4 继续使用原来的 `raw/2048`，避免未完成旧版升级研究时改变旧模型。

## 官方证据链

目标仍为 SC2Editor_x64.exe 5.0.15.96516，SHA256 `52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。以下为 RVA。

1. `1dc1530` 将字符串 `p_uvRangeOffset` 注册到着色器描述对象 `+0x3b6`，长度 8 字节。
2. `ac840` 把该描述对象放在 VA `0x148ba65a0`，参数 handle 因此位于 `0x148ba6956`。
3. `1c7fbc0` 从 draw+0x68 的区域记录读取 +0x28/+0x2c，直接复制到上述常量槽；另一条实例化路径同样复制这8字节。
4. 从客户端 CASC 提取的原始 `vsmodelvertexformat.fx:TranslateVert` 对 UV0 到 UV3 都执行 `src.vUV * p_uvRangeOffset.x + p_uvRangeOffset.y`。
5. `1c7f9e0` 等初始化路径使用默认 `(16,0)`；`1c7ff50` 的旧顶点转存路径能看到 short 与 1/2048、2048 的转换。不能只凭默认值16就改写所有旧版本的读取行为。

证据目录 `reverse/evidence/region-uv-001` 至 `region-uv-004` 保存反编译、汇编及输入 hash。记录中的地址和 shader 公式是直接证据。SNORM 输入按图形 API 的有符号归一化语义移植；本轮没有完整复原所有后端的顶点声明选择，因此不宣称已经逐位验证所有格式和后端。

## 验证

- `reverse/verify_region_uv.py`：在 Unicorn 执行原始 `1c7fc46..1c7fc83` 上传指令，5 组参数逐字节一致。输入为合成 draw/region/常量表，不执行整条绘制路径。
- `tests/region-uv.test.cjs`：实际 TypeScript 解析器读取 v3/v4/v5，检查真实 Region.render 的参数绑定以及跨区域重设。
- `tests/region_uv_view.py`：实际生产顶点着色器在 Qt WebGL 中渲染140组 UV0–UV3、边界 short、新旧区域样本。像素与公式误差不超过1/255；再加载真实光圈并切回旧版蓝色信标。
- 打包回归包含光圈、纯粒子轰击、普通网格与其他粒子效果。

修复后密集重复条纹消失，圆环与竖向闪电恢复。模型的材质引用0为类型2（位移），用于一个粒子发射器；该通道尚未渲染，因此官方图中的地面扭曲仍缺失。光照、bloom、相机、动画相位也未完成官方同步验收。`officialParityVerified` 保持 false。
