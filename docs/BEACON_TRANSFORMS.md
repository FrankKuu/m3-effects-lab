# 蓝色信标：BBSC、UV 与粒子尺寸

日期：2026-10-01。目标二进制：SC2Editor_x64.exe 5.0.15.96516。
SHA256：`52a42a1eba69cf3a87ba3b23907dea1ba3143e14f034ecd1afd2a559759c17e5`。
以下地址均为 RVA，ImageBase 为 `0x140000000`。

## 骨骼 billboard

模型 aibeacondetect.m3 的 `BBSC v0` 记录长 48 字节，绑定 bone 1（Dummy001），type=6，cameraLookAt=1。旧渲染器仅检查 BONE flags，遗漏了独立 BBSC 数据。

- `1cb7850` 修复 MODL+0x330 的 BBSC 引用。
- `1c8de70` 将记录按 0x30 步长绑定运行时对象。
- `1c8df10` 执行 billboard 更新；`1c8dea0` 负责方向归一化。
- BBSC+0x0c 为 boneIndex，+0x0e 为 type，+0x0f 为 cameraLookAt。
- type 6：d = normalize(bonePosition - eye)，right = normalize(cross(d, cameraUp))，z = normalize(cross(right, d))；三根局部轴为 right、d、z。cameraLookAt=0 时直接使用 cameraDirection。
- 根骨骼：basisQuaternion * animatedLocalQuaternion；有骨骼父节点时，改用 BBSC+0x20 的修正四元数。最后乘父世界旋转的逆，得到局部旋转。位置和缩放仍取动画值。

实现位于 `vendor/viewer/src/viewer/handlers/m3/skeleton.ts`。报告读取 BBSC 后绑定给骨架。暂停时每次相机更新仍重算骨架并上传骨骼纹理，以便子网格跟随。

## UV 矩阵

`1c099d0` 的材质更新和 `1c0dad0` 的动画路径调用 `1c0f690`。对默认 flags=0/0，以列向量记法：

```
uv3 = (uv.x - 0.5 - offset.x, uv.y - 0.5 - offset.y, -0.5)
out.xy = (S * Rz * Ry * Rx * uv3).xy + (0.5, 0.5)
```

angle 使用弧度；先旋转，再按输出轴 tiling。不是先 tiling 再旋转，也不是最后加 offset。虽然输入 UV 的 z=0，旋转前的中心偏移包括 z=-0.5，不能忽略 X/Y 角度。

`pscommon.fx:GetUVEmitter` 对 (u,v,0,1) 乘矩阵。Lab 将两行 vec4 传入网格和粒子共用的材质片元程序。信标的 angleZ=-pi/2、tiling=(1,3)，原先顺序导致纵向出现三个重复光柱。

默认矩阵已经验证；其他投影模式、flipbook 与 UV 动画组合顺序尚未覆盖全部分支。

## 粒子尺寸：生成、上传、展开

1. `1bd93e0` 在 particle+0x58/+0x5a/+0x5c 写三项尺寸。尺寸乘128、再乘 scaleRatio，CVTTSS2SI 向零截断，保存低16位。普通生成路径 scaleRatio=1；复制/替代骨骼路径需要另算缩放比，Lab 尚未实现该路径。
2. `1c94100` 把粒子+0x58 的打包字段原样复制到顶点+0x10；普通顶点步长0x74。
3. RVA `3ba83a8` 的四组 int16 顶点偏移是 (-1,+1)、(+1,+1)、(-1,-1)、(+1,-1)。没有隐藏的两倍顶点偏移。
4. 官方 `particle.fx` 使用 int4 vSize 并除256，然后进行生命周期插值。
5. `1c94980` 计算骨骼矩阵三根基向量长度的最大值作为 elementScale；着色器展开顶点时乘此值。

因此普通路径半尺寸为 `signed16(trunc(float32(size*128)))/256`，插值后才乘骨骼缩放。不可直接把文件尺寸当半径。TAIL 的位移 clamp 仍用未乘 elementScale 的尺寸，TRAIL 的中心回退使用最终缩放后的轴。

Lab 支持的 0/1/7/10 类型已采用上述尺寸流程。variation、复制发射器和旧 PAR 升级默认值仍有未还原部分。

## 可重复验证与边界

- `reverse/verify_beacon_transforms.py`：执行原始 UV 函数，生成42组矩阵；执行原始 type6 根骨骼朝向/四元数运算，生成30组样本。
- billboard oracle 提供合成骨骼位置，绕过惰性变换求值调用，并在旋转 setter 前截取结果；不是完整引擎运行。有父骨骼分支来自静态反编译，尚未用机器码样本覆盖。
- `reverse/verify_particle_sizes.py`：执行 `1bd9cd4..1bd9d26` 原始尺寸打包指令，生成72组三通道样本，并从 PE 校验顶点角点常量。输入是合成的已求值尺寸/缩放比，不包含整个 spawn 函数。
- `tests/model-transforms.test.cjs` 和 `tests/particle-geometry.test.cjs` 将实际 JS 函数与上述原始指令输出比较。
- `tests/beacon_view.py` 在 Qt WebEngine 中检查暂停转动相机、回到原相机后像素复现和 WebGL 错误。

截图中顶部图标与连续光柱已恢复；自动取景同时包含网格 bounds 与粒子中心 bounds，避免仅按粒子取景裁掉图标。这个取景不保证覆盖所有长尾的完整顶点范围。

尚未达到官方像素一致：向下细线、旧 PAR v12 升级、发射时序、光照/bloom、其他 billboard 类型、朝向量化仍待继续逆向。因此 `officialParityVerified` 保持 false。
