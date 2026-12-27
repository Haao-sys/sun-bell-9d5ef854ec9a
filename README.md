# 《晨钟第一响》　SUN BELL

[播放全片](07_output/SunBell.mp4) · [各镜中帧](08_preview/overview.png) · [Blender 工程](01_project/SunBell.blend) · [验算记录](evidence/scene.txt) · [权利说明](RIGHTS.md)

![成片第 77 帧](04_render/SH020/F_0077.png)

天还没亮，守钟人午站在悬空石台上，把散落的火星收拢到掌心。右手蓄力，左脚踏出，火球带着三股焰尾飞向铜钟。钟心和火球相碰，向外迸出放射状金焰。铜钟摆动，山门的灯依次亮起。

本件对应 [客户代发] Blender 工程 BA-214/270｜人物技能特效：火球蓄力、投出、命中爆裂（平台托管 $30）。类别为人物技能特效。片长 **12 秒**，共 288 帧、6 个镜头。全长 12 秒，在本单 15 秒上限以内，按本单托管的固定价 30 美元结算。实际成交及结算以订单记录为准。仅提交本件供客户看片验收。

## 分镜

点镜号播放单镜低码率小样。「三帧」按首、中、尾排列。「核对」的左右两幅分别从本片交付序列和另一个进程读取原工程重渲得到。各镜中帧以两端帧号平均值向下取整。

| 镜号 | 含首尾帧 | 中帧 | 看点 | 图 |
| --- | ---: | ---: | --- | --- |
| [SH010](08_preview/SH010/small.mp4) | 1–46 | 23 | 从山间石台朝铜钟推进。守钟人摊开右掌，第一点火亮起。 | [三帧](08_preview/SH010/contact.png) · [核对](08_preview/SH010/check.png) |
| [SH020](08_preview/SH020/small.mp4) | 47–111 | 79 | 镜头绕到掌边，零散火星汇入掌心。火球逐渐变亮。 | [三帧](08_preview/SH020/contact.png) · [核对](08_preview/SH020/check.png) |
| [SH030](08_preview/SH030/small.mp4) | 112–154 | 133 | 守钟人回身引臂，跨步投出。掌心收势，火球离手。 | [三帧](08_preview/SH030/contact.png) · [核对](08_preview/SH030/check.png) |
| [SH040](08_preview/SH040/small.mp4) | 155–189 | 172 | 镜头沿着三股焰尾平移。火球飞过日晷，朝钟面逼近。 | [三帧](08_preview/SH040/contact.png) · [核对](08_preview/SH040/check.png) |
| [SH050](08_preview/SH050/small.mp4) | 190–240 | 215 | 钟心爆开一道金光，放射焰、热浪和火星由内向外展开，铜钟被撞得向后摆。 | [三帧](08_preview/SH050/contact.png) · [核对](08_preview/SH050/check.png) |
| [SH060](08_preview/SH060/small.mp4) | 241–288 | 264 | 火星熄灭，守钟人放松肩膀，钟下的灯光一直延伸向远方。 | [三帧](08_preview/SH060/contact.png) · [核对](08_preview/SH060/check.png) |

## 可编辑内容

01 日晷石台，02 铜钟与钟架，03 远山，04 角色 Noon，05 为上衣和左右衣袖的连续权重蒙皮，06 为 31 骨 FK 绑定，07 掌心挂点和火球，08 焰尾，09 爆裂、冲击环与火星，10 为六台镜头相机。

30 帧起火。挂点 Attach | R palm 随右掌骨运动，Sun | cast 用复制位置约束跟随至 143 帧，144 帧转为独立轨迹。190 帧球体前缘与钟心相接，触发闪光、42 支放射焰、四层冲击环、55 粒余烬和钟摆。火球表面由 4D 噪波、视角和色带控制。可在几何节点组 FX | Impact crown | 42 instanced rays 中修改射线，调整修改器的半径、长度、粗细关键帧。合成器保留辉光节点。

在 Blender 4.5.18 LTS 中打开 [SunBell.blend](01_project/SunBell.blend)。按小键盘 0 可进入当前相机。用时间轴切换镜头，标记与相机一一对应。为便于修改，保存时使用材质色实体预览，最终材质光照以 Cycles 渲染为准。保存副本后再修改，脚本自动执行可保持关闭。工程单位为公制，Unit Scale 为 1。每镜的输出目录位于该相机的自定义属性里。

## 核对文件与重渲

完整下载到空目录后再打开。以下命令在解压后的工程根目录运行。验收脚本只读原件，复渲默认写入独立目录。使用正常 Python，不启用优化模式。单纯看片无需 Python。

```sh
python integrity.py
python verify.py
python render.py --first 23 --last 23 --out recheck
python 05_edit/encode.py --verify --out .
```

- integrity.py 只用 Python 标准库，逐项核对 SHA-256、镜头帧号、清单及 PNG 头。文件清单覆盖除清单本身外的全部内容。
- verify.py 和 render.py 使用 Python 3.11.9 与 bpy 4.5.18。前者重新打开工程检查动作，后者按标记切分目录。也可在 Blender 4.5.18 命令行运行下面的单帧复渲。若要生成完整序列，省略首尾参数。输出已有同名文件时默认停下，明确传入 --resume 才跳过现存格式合规的图片。切换版本或修改源文件请指定空目录。
- 渲染尺寸 1280×720，24 fps，Cycles CPU，5 采样，Standard，PNG RGB 16 位。F12 渲染当前帧，单独保存时参考 [shotlist.csv](shotlist.csv) 的路径。分镜输出使用 render.py，普通界面渲染动画默认写入首镜目录。脚本保留像素与颜色块，去除可能含设备信息的 PNG 附注。不同平台、构建或计算设备可能有细微数值差异。
- [编码工程](05_edit/encode.py) 使用 Python 3.11.9、NumPy 1.26.4 和 imageio-ffmpeg 0.6.0，实际后端为 FFmpeg 7.1。运行 python 05_edit/encode.py --out recut 可从 04_render 重新生成成片与单镜小样。只核验交付视频使用上面的 --verify --out . 命令。视频为 8 位 H.264，4:2:0，BT.709，24 fps，音轨数 0。颜色深度高于视频的原始 PNG 全部保留。
- [证据目录](evidence/) 内有真实场景验证、逐帧渲染摘要、完整解码检查及中帧复渲摘要。清单 [manifest.json](manifest.json) 包含项目、镜头、授权与文件信息。[合同附件](ATTACHMENT.md) 索引本版本及其授权范围。

```sh
blender --background --factory-startup --disable-autoexec --python render.py -- --first 23 --last 23 --out blender-check
```

所有镜头都在同一时间轴内按标记直接剪切。无额外变速、混帧、插帧或外部后期工程。复核新版本时请注明镜号、帧号与预期变化。原范围内包含三轮修正。验收以客户的实际答复为准。
