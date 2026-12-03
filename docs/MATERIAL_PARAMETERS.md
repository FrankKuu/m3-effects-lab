# M3 材质参数：官方 CPU 实现与着色器证据

标准特效的 `priority` 字段、官方排序调用链及查看器实现范围见 [材质绘制优先级](MATERIAL_PRIORITY.md)。

`uvSource=6` 会跳过普通偏移、旋转、缩放变换，依据和方形截边修复见 [粒子 Flipbook UV](PARTICLE_FLIPBOOK_UV.md)。

本说明记录 **SC2 5.0.15.96516** 中已追踪的材质参数行为。依据是官方编辑器机器码与客户端内的官方 `.fx` 着色器源码。当前已打通主要材质的“文件字段 → 动画求值/运行时 → shader 参数 → 像素公式”；尚未证明独立预览器与官方引擎画面一致，本轮后续已将部分公式接入预览器，具体范围见 [渲染器更新说明](RENDERER_MATERIAL_UPDATE.md)。

## 来源与可复查范围

- 编辑器：`Support64/SC2Editor_x64.exe`。
- SHA256：`52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`；ImageBase `0x140000000`。本文函数地址均为 **RVA**。
- 官方 shader：从本地游戏 CASC 的 `mods/core.sc2mod/base.sc2data/shaders/` 提取 **86 个文件**，共 620,074 字节，逐个校验 CASC 内容 MD5 并记录 SHA256。它们是资源包内可读源码。
- 两份安装的 `.build.info` 均为 `SC2.5.0.15.96516`，Build Key 均为 `994c5743236d6cf06b73242813df9146`。这使版本证据一致，但不等于已经核对每个实际使用的 GPU 编译变体。
- [来源与文件哈希](../reverse/evidence/official-shaders/manifest.json)、[31 条机器可读结论](../reverse/evidence/material-findings.json)、[295 个函数的合并索引](../reverse/evidence/materials-current/decompiled/index.json)。函数集合包含共用代码和先前粒子种子，并非全部是材质专用函数。
- [字段布局](../reverse/evidence/material-layouts.json)来自社区 schema，用来对齐序列化偏移；[shader 名称映射](../reverse/evidence/material-bindings.json)来自官方注册函数。社区字段名与当前版本实现不一致时，以明确的版本证据为准。

证据分三层：**原始机器码模拟验证**、**静态反编译/汇编追踪**、**官方 shader 源码公式**。CPU 端注册了某个选项不等于该效果一定开启，质量档位、绘制 pass、运行时标志和平台编译分支仍会改变结果。

## 需要修正的旧认识

1. `MAT.flags & 0x4` 在这个版本中参与 **NormalBlending**。旧 schema 的 `unfogged` 名称不能解释这个行为。`0x08000000` 控制第二张法线混合遮罩。
2. `LAYR.flags & 0x4000/0x8000` 确实参与 Fresnel 方向变换，并非可以忽略的标志。
3. `LAYR.Clamp` 只有在 `(flags & 0xc0) != 0 && (flags & 0x20) != 0` 时提交为真。
4. 贴图层的乘色、加色、反相和 Clamp 都处理 **RGBA**，不能只作用于 RGB。
5. 漫反射贴图 alpha 不会自动成为模型最终透明度。最终 alpha 主要由独立 alpha mask、顶点 alpha、实例透明度和深度淡出构成；漫反射 alpha 还可能用于队伍色。
6. `layerBlendType` 在已检查的标准材质路径中对应 **EnvioOp**；`emisMode` 对应 **Emissive2Op**。它们不是名字所暗示的全局混合开关。

## 通用贴图层 LAYR_v26

结构大小 `0x1d0`。下面是 shader 中的执行顺序，不能随意换序：

```text
纹理采样 / 常量颜色
  → 可选 mask
  → 通道选择
  → alpha 因子
  → 队伍色处理
  → RGBA 反相
  → RGBA 乘色和加色
  → 可选 saturate
  → 可选 Fresnel 乘 RGBA
```

CPU 提交函数：[1db49e0.c](../reverse/evidence/materials-current/decompiled/1db49e0.c)。像素处理：[psmateriallayer.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/psmateriallayer.fx)，采样：[psmateriallayercolor.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/psmateriallayercolor.fx)。

| 字段/偏移 | 官方处理与实际含义 |
|---|---|
| `colorChannelSetting +0x2c` | 0=RGB，强制 alpha=1；1=保留 RGBA；2=AAAA；3=RRRR；4=GGGG；5=BBBB。单通道复制到全部四个分量。 |
| `flags +0x24 / 0x400` | 使用动画求值后的常量颜色，跳过纹理采样；后面的层处理依然执行。 |
| `flags / 0x10` | `RGBA = 1 - RGBA`，发生在队伍色处理之后、乘加之前。 |
| `flags / 0x20,0x40,0x80` | Clamp 的 CPU 条件为上文组合。shader 先 `RGBA=RGBA*M+A`，再可选截到 `[0,1]`。 |
| `brightMult +0x30` / `midtoneOffset +0x44` | 动画注册分别受 `0x40/0x80` 控制。补查 materials-010：1c10a50/1c10930/1c105c0 注册类型0/1/2，1c0dad0 分别写常量 x/y/z；因此 brightMult=M、midtoneOffset=A、brightness=alpha 因子。 |
| `flags / 0x4,0x8` | wrapX、wrapY 对应内部 sampler ID：无/X/Y/XY 为 2/7/8/9；这不是 Direct3D 枚举。 |
| `uvSource +0x28` | 传入 UVMapping；UV0=0、UV1=1、粒子 flipbook=6、UV2=9、UV3=10、屏幕=15、三平面=16..18。完整枚举见 materialdefines.fx。 |
| `rttChannel +0x64` | 不为 -1 时启用 RTT；采样前 `uv.xy=uv.xy*scale.zw+offset.xy`。 |
| `unknownbd3f7b5d +0x19c` | 三平面 UV 共用索引；-1 转为18，表示自行产生；0..17 引用其他层的 UV。 |
| `fresnelType +0x1a0` | 0=不用 Fresnel；1=标准；2=反向。 |
| `fresnelExponent +0x1a4` | 幂指数，作用于角度响应。 |
| `fresnelMin +0x1a8` | Fresnel 最后加上的 bias。 |
| `fresnelMaxOffset +0x1ac` | Fresnel 最后乘上的 scale，**不是直接的最终最大值**。 |
| `flags / 0x4000,0x8000` | mode=bit14 ? 1+bit15 : 0。1=变换观察方向；2=变换后归一化；0=不变换。 |
| `flags / 0x20000` | 选择单面 `saturate(-dot)` 分支，替代双面 `abs(dot)` 分支。 |

Fresnel 的完整标量部分为：

```text
V = shader 使用的观察方向；如启用方向变换，先处理 V
q = bit17 ? 1-saturate(-dot(N,V)) : 1-abs(dot(N,V))
f = pow(max(q,0.0001), exponent)
if mode==2: f=1-f
f = saturate(f*maxOffset + min)
if mode!=0: RGBA *= f
```

方向变换矩阵还使用 `+0x1b0..+0x1cc` 的向量、mask、yaw/pitch；局部空间开关由 CPU 处理。不要用一个通用“边缘发光强度”替代这组字段。

队伍色发生在选通道之后，但使用原始样本 `cColor.a` 作为混合依据。漫反射队伍色会使用 `saturate(pow(cColor.a,intensity.x))`，自发光队伍色直接用 `cColor.a`；相应分支把结果 alpha 重置为1。

### 层混合操作与帧缓冲混合必须分开

下表来自 `CombineLayerColor`。C 为当前 RGB，L 为经过层处理后的 RGBA：

| 层 op | 公式 |
|---|---|
| 0 MOD | `C * L.rgb` |
| 1 MOD2X | `2 * C * L.rgb` |
| 2 ADD | `C + L.rgb * L.a` |
| 3 LERP | `lerp(C,L.rgb,L.a)` |
| 4 TEAMCOLOR_EMISSIVE_ADD | `C + saturate(pow(L.a,intensity.y))*emissiveTeamColor.rgb` |
| 5 TEAMCOLOR_DIFFUSE_ADD | `C + L.a*diffuseTeamColor.rgb` |
| 6 ADD_NO_ALPHA | `C + L.rgb` |

环境层用另一函数 `ApplyEnv`：仅处理 op 0、2、3；0/2 用 mask.rgb，3 用 mask.a。其余值直接保留 C，不能套用上面的通用表。

## 标准材质 MAT_v20

大小 `0x160`。入口包括：初始化 `1c164a0`、shader 变体 `1da4a50`、质量裁剪 `1da67e0`、常量提交 `1c14ec0`、动画更新 `1c11cf0`、运行时 blend/alpha `1c18bd0`、绘制状态 `1c17040`。

### 参数到像素的对应

| 参数 | 官方路径及渲染影响 |
|---|---|
| `specularity +0x20` | 传给光照常量；有 SpecularExponent 层时，其 alpha **平方**后乘该指数。用于高光形状，而非直接 RGB 亮度。 |
| `specMult +0x2c` | 影响高光强度。前向光照在 CPU 调整光源高光乘数；延迟高光输出另乘 packed constant.x，不能两边重复乘。 |
| `emisMult +0x30` | 进入光照/场景调整后的 emissive multiplier。只乘加法路径中的自发光累积量，不是无条件乘模型最终 RGB。 |
| `envConstMult/+0x34, envDiffMult/+0x38, envSpecMult/+0x3c` | 启用 EnvioMultipliers 时，环境颜色乘 `constant + diffuseLight*diff + specularLight*spec`，再按环境层操作混合。 |
| `layerBlendType +0x11c` | 提交 EnvioOp，影响环境层。 |
| `emisBlendType +0x120` / `emisMode +0x124` | 分别提交第一、第二自发光层操作。 |
| `specType +0x128` | 0=RGB，1=alpha-only 的高光处理路径；还影响初始化时通道修正。 |
| `depthBlendFalloff +0x24` | 软粒子深度阈值。启用后，距离场景交界越近，最终 alpha 越小，减轻穿插硬边。 |
| `parallaxHeight +0x12c` | 动画求值后进入高度比例；新 POM 路径对切线空间视线缩放，使用参数12的线性搜索和4次二分搜索。旧 POM 路径另有实现。 |
| `flags / 0x4` | 开启法线混合；0x08000000 启用第二遮罩。 |
| `normalBlendMaskFactor +0x154` | 遮罩通道权重，形成带正负号的法线混合量，公式见下。 |
| `flags / 0x8` | 双面，还会与运行时 additionalFlags 的 bit10 合并。 |
| `additionalFlags / 0x4,0x8` | 与运行时上下文合并后控制顶点 RGB 与 alpha。不能仅看文件值。 |
| `flags / 0x40000000` | 最后对标准材质输出 RGBA 执行 saturate。 |
| `blendMode +0x14` / `cutoutThresh +0x28` | 同时影响运行时状态与透明度测试，见下一节。 |

法线混合：先 `b=clamp(dot(mask1,factors1)+可选dot(mask2,factors2),-1,1)`，再 `b*=abs(b)`；负号选择 normal1，非负选择 normal2；最终 `normalize(lerp(baseNormal,chosenNormal,abs(b)))`。所以权重正负不只是增强/减弱，还选择不同法线图。

普通法线图不是始终读 RGB：启用 `b_DXNStyleNormalMaps` 时从 **alpha/green** 解出 XY，重建 Z；否则 `RGB*2-1`。纹理格式到该开关的完整选择路径还需补证。

自发光：第一层 MOD/MOD2X/LERP 直接修改已光照 RGB，其余操作进入单独的 emissive 累积器。一旦第一层使用累积器，第二层也对该累积器运算。最终仅累积器乘有效 emis multiplier 再加回结果。这解释了“同一个 emisMult，在不同混合设置下表现不同”。

软粒子：`d=max(0,sceneDepth-viewY)`；当 `d<threshold` 时 `alpha*=d/threshold`。启用条件还包括非 opaque blend、additionalFlags、MAT.flags bit18、pass 类型与质量档位；阈值零时不应自行添加除零运算。

### 透明度的实际流程

纹理上传必须保留未预乘的 RGB/alpha。RGB 通道层可以忽略纹理自身 alpha，改用其他遮罩控制透明度；浏览器默认 ImageBitmap 预乘会在 Add 计算前破坏这种数据。已修复的火焰案例和 GPU 验证见 [TEXTURE_CHANNELS.md](TEXTURE_CHANNELS.md)。

```text
alpha = 1
alpha *= 可选 saturate(vertexAlpha)
alpha *= runtimeAlpha1 * runtimeAlpha2
alpha *= 可选深度淡出
fade = alpha
alpha *= 可选 alphaMask1
alpha *= 可选 (alphaMask2 + 1e-8)
若不是 BlendAdd: fade = alpha
若 ModAlpha: RGB *= fade
```

BlendAdd 保存的是遮罩之前的 fade。这与把最终 alpha 无条件乘 RGB 不同。alphaMask 第一层初始化时，channel 0/1 会被修正为2；specType!=1 时，specularLayer 的 channel1 会被修正为0。统一按原始 channel 读取所有槽位会偏离官方行为。

设 `a=float32(runtimeAlpha1*runtimeAlpha2)`，`fadeNeeded=(a<1) 或 顶点alpha启用`：

| 文件 blendMode | 实际 mode |
|---|---|
| 0 且 fadeNeeded | 1 |
| 2 且 fadeNeeded | 3 |
| 其余 | 保持原值 |

实际 mode0..7 再通过 RVA `0x3ba5d08` 的表变为内部状态 `[0,1,2,3,5,6,5,4]`。**后端 source/destination blend factor 尚未完整追到，不能把这些内部编号当作 Direct3D/OpenGL 常量。**

在已验证的 alpha `[0,1]` 范围，cutout byte 为：原值0则0，否则 `uint8(trunc(max(1,float32(fileCutout*a))))`。透明度降低时连 cutout 阈值也会改变；图形后端比较函数还需核对。

## 扭曲材质 DIS_v4

更新 `1ca46f0` 将 `strengthFactor +0x10` 动画结果存到 runtime+0x90；`1ca4d20` 使用 normalLayer、strengthLayer，提交：

```text
strength2D.x = strength / viewValue254 * runtimeAlpha * 0.1
strength2D.y = strength / viewValue258 * runtimeAlpha * 0.1
```

相机 RVA `1b62050` 与原始机器码测试现已确认：两个 viewValue 为单位视深处的投影视野跨度，对应 `2 / projectionScale`，不是像素宽高。详见 [位移材质还原](DISPLACEMENT_REVERSE.md)。[psdisplacement.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/psdisplacement.fx)明确显示后续为屏幕背景扭曲：

```text
Nview = viewTransform * normal
offset = Nview.xz / viewY * strength2D * strengthLayer.a * viewportScale
displacedUV = backgroundUV + offset
结果 = sceneColor(displacedUV)
```

可选再用顶点 alpha 调节强度。开启 distortionDepthFix 时，如果位移后采到遮挡在前面的物体，会取消位移。之后 copyback pass 把中间结果写回。单独移动模型顶点或扭曲自身 UV 无法还原此材质；需要场景颜色、场景深度与中间渲染目标。

## 体积 VOL_v0 与体积噪声 VON_v0

两者共用 [psvolume.fx](../reverse/evidence/official-shaders/mods/core.sc2mod/base.sc2data/shaders/psvolume.fx)，但算法不同。

**均匀体积 VOL**：`volumeDensity +0x14` 动画 → runtime+0x88 → `p_fDensity`。多 pass 得到厚度，`t=max(0,thickness*density)`；线性模式 alpha=`saturate(t)`，指数模式 alpha=`1-saturate(exp(-t))`。颜色层提供 RGB；VolumeMod 开启时 RGB 也乘该 alpha。线性/指数的文件字段选择尚未完全定位，不能把社区 unknown 字段直接改名。

**噪声体积 VON**：

| 文件字段 | 运行时/效果 |
|---|---|
| density +0x14 | runtime+0x88，每一步噪声累积的密度系数。 |
| nearPlane +0x28 | runtime+0xe0，沿体积采样射线开始显现的位置。 |
| falloff +0x3c | runtime+0xe4，`saturate((distanceAlongRay-nearPlane)*falloff)` 的比例。 |
| colorLayer +0x50 | 最终 RGB 调色层。 |
| noise1Layer/+0x5c, noise2Layer/+0x68 | 两张噪声图取平均；两者 sampler 内部状态都固定为9。 |
| scrollRate +0x74 | runtime+0xb0；乘 timeCounter*0.001，第一张噪声加滚动量、第二张减滚动量。计时字段单位仍待确认。 |
| translation/+0x98, scale/+0xbc, rotation/+0xe0 | runtime+0xbc/+0xc8/+0xd4，参与 View2UV 矩阵，并结合模型包围盒、模型变换与相机。 |

shader 最多迭代40步，每步：

```text
noise = (sample1 + sample2)/2
w = noise.a * density * saturate((distanceAlongRay-nearPlane)*falloff)
sum.rgb += noise.rgb*w
输出 = saturate(float4(color.rgb, sum.r))
```

随后 RGB 还混入地图雾。注意源码没有额外乘步长的能量权重，输出 alpha 使用 sum.r，而不是 sum.a；噪声采样直接进入循环，没有对两张噪声层调用完整的通用颜色处理流水线。摄像机处于体积内/外时 pass 与入口深度计算不同，需要场景深度和背面深度。

## 复合、地形与菌毯

**CMP_v2 / CMS_v0**：`1c7b810` 遍历子材质，各自更新动画，计算 section 的 `alphaFactor +0x4`，把 `sectionAlpha * parentAlpha` 以及另一透明度因子传给子材质。`1c7bda0` 可以递归寻找嵌套复合材质的绘制项，`1c7cb90` 调用对应子材质的 draw。不能简化成“一张 shader 把所有层颜色相加”；还要保留子材质类型、pass、状态与次序。

**TER / CREP 候选路径**：`1c26980`、`1ca58d0` 使用 `TerrainAlphaMask` 通用层和场景材质资源。`psterraindoodad.fx`、`pscreep.fx` 依赖地图地形 diffuse/normal、菌毯覆盖图、边缘法线、颜色与透明过渡等。M3 内的单个 layer 引用不足以还原最终地图外观。CREP 的构造器关联仍保留候选标记；不要只凭工厂表下标等同文件材质类型。

## 验证与后续实现边界

[机器码验证报告](../reverse/evidence/material-code-verification.json)：原始 `1db49e0` 在隔离模拟器中执行，验证150组 LAYR 参数组合和1个空层分支；原始 `1c18bd0` 验证640组 blend/alpha/cutout/双面组合。模拟 shader 注册表与运行时输入由测试提供，未运行图形 API。

官方 shader 的86个文件已核对提取哈希；这证明文档有原始公式依据，但不是 GPU 画面对照测试。尚未完成：

- 所有 MAT/LAYR 未知字段、动画亮度常量完整打包和所有类型的加载分支。
- 后端 blend factor、alpha compare、sampler 细节、排序和全部 pass 调度。
- 灯光/HDR/雾/色彩空间、阴影、RTT 与平台 shader 变体的完整环境复现。
- 以编辑器模型预览为基准的图像验收。

预览器实现可按已确认依赖推进：通用层流水线与标准材质 → 正确透明状态/软粒子 → 场景颜色与深度支持 → DIS → VOL/VON → CMP 子材质调度 → 地形/菌毯上下文。优先按官方公式和条件移植，再用编辑器预览验收。

AI 查询见 [reverse/README.md](../reverse/README.md)：项目内材料证据 MCP 提供函数、结论、shader 源码及搜索，均只读。原始商业客户端源码保留本地研究用途，未上传或发布。


## 环境颜色层实现更新（2026-10-01）

常量及现有 UV 环境层现已接入标准材质。ApplyEnv、遮罩 alpha、CPU 乘数开关及当前支持边界见 [火球环境层与圆柱条带](FIREBALL_ENVIRONMENT_AND_CYLINDER.md)。不支持的反射/投影坐标仍禁用，不代表完整环境反射或场景光照已还原。


## 半透明自发光的输出截断修正（2026-10-01）

Lab 将 mode1/3 的 RGB 源 alpha 乘法提前到 shader，避免 RGBA8 在混合前丢失超过1的自发光。保留原始材质数值及 ClampOutput，未加入完整 HDR。证据、像素验证及限制见 [半透明自发光](TRANSLUCENT_EMISSIVE.md)。
