# 三相飞龙 · Triune Wyverns

**Minecraft Java 1.18.2（Forge）纯客户端冰火传说龙类外观重制模组。**  
以三种独立设计的单头双足飞龙——火龙「烬冠」、冰龙「霜冕」、雷龙「掣电」——替换《冰火传说》（Ice and Fire）的火龙、冰龙、雷龙以及摆放的龙头骨。零 Mixin、不改存档、不增减实体或物品，原有骑乘、战斗、驯服、成长与联机逻辑保持不变。

> *Client-side cosmetic wyvern overhaul for Ice and Fire: Dragons (MC 1.18.2 / Forge 40.3.12). Replaces Fire, Ice, and Lightning dragons and placed dragon skulls with three distinct bipedal wyvern models in both **Minecraft Block Edition** and **Realism Edition**, without Mixins or save-format changes.*

---

## 实机效果预览（Minecraft 方块版 · 原生光照无光影）

![三龙同屏实机对比：火龙「烬冠」、冰龙「霜冕」、雷龙「掣电」](docs/screenshots/mc-three-wyverns.png)

| 火龙「烬冠」针叶林特写 | 冰龙「霜冕」与全套冰龙钢甲 |
| :---: | :---: |
| ![火龙头部特写](docs/screenshots/mc-fire-head.png) | ![冰龙与冰龙钢甲](docs/screenshots/mc-ice-armor.png) |

| 雷龙「掣电」空中展翼 | 骑乘视角（自动隐藏骑手处背棘） |
| :---: | :---: |
| ![雷龙空中展翼](docs/screenshots/mc-lightning-flying.png) | ![第三人称骑乘](docs/screenshots/mc-fire-riding.png) |

| 骷髅雷龙（翼指骨贴地校正） | 写实版离线 3D 展厅预览 |
| :---: | :---: |
| ![骷髅雷龙](docs/screenshots/mc-skeletal-lightning.png) | ![写实版火龙预览](docs/screenshots/realism-fire-viewer.png) |

---

## 下载与两个版本

成品 JAR、离线 WebGL 2 3D 展厅、Blockbench / Blender / GLB 可编辑工程与校验清单均发布在 **[GitHub Releases (v2.0.0)](https://github.com/kenny245/Triune-Wyverns/releases/tag/v2.0.0)**：

| 版本 | 特点 | 游戏客户端文件 | 离线 3D 预览与工程包 |
| --- | --- | --- | --- |
| **Minecraft 方块版（推荐日常游玩）** | 512 × 512 像素贴图、真镂空方块颅骨、贴合原版画风；1440×810 纯原版 Forge 下三龙五阶同屏约 143 FPS | `TriuneWyverns-MC-2.0.0-forge-1.18.2.jar` | `TriuneWyverns-MC-3D.html` · `三相飞龙-方块版.zip`（含 Blockbench / GLB / 12 张贴图） |
| **写实版** | 高面数写实雕塑网格、顶点色多变体染色、3 档距离 LOD | `TriuneWyverns-2.0.0-forge-1.18.2.jar` | `TriuneWyverns-3D.html` · `三相飞龙-写实版.zip`（含 Blender 5.2 场景与 GLB） |

### 安装与卸载

1. 确认环境为 **Minecraft Java 1.18.2 / Forge 40.3.12（Java 17）**，已安装 **Ice and Fire 2.1.13** 与 **Citadel 1.11.3**。
2. 关闭游戏，**只选一个版本**的 JAR 放入客户端实例的 `mods` 目录，保留冰火传说和 Citadel 原文件。两版使用相同模组 ID（`triunewyverns`），**不要同时安装**。
3. 服务端与世界存档无需安装本项目；关闭游戏后取出 JAR 即可完全还原。

### 技术特性

- **零 Mixin、纯客户端注册**：在 `InterModEnqueueEvent` 阶段接管冰火三条龙与龙头骨渲染器，保留宿主的 `TabulaModel` 动画器、乘客渲染、旗帜和雷电效果。
- **自定义 `.twm`（TWV2）多骨骼蒙皮网格**：支持最多 8 骨骼权重融合、3 档距离 LOD、双面翼膜动态重算法线。
- **游戏状态全联动**：自动响应 1~5 阶龙龄角冠生长、雌雄二态、4 种鳞色、8 种龙甲着色、吐息口腔内发光、骑乘背棘自动避让、腕爪接地 IK、睡姿龙头防陷地以及倒地/骷髅形态翼指贴地限位。

---

## 源码布局

| 路径 | 内容 |
| --- | --- |
| `src/main/java/wyverns` | Forge 客户端入口、渲染器、关节变换、翼膜插值和头骨 |
| `src/main/resources` | 已烘焙的写实网格（`.twm`）、贴图和模组描述 |
| `block` | Minecraft 方块版的分块造型、像素调色板、游戏资源和 Blockbench 导出器 |
| `atelier` | 原创写实雕塑、程序化纹理、展示动作、GLB、Blender 场景和离线展厅 |
| `tools` | 本机构建、原模组关节读取和交付打包脚本 |
| `docs/screenshots` | 无头实机测试与展厅截图 |

---

## 从已烘焙资源构建

使用已安装的 Forge 1.18.2 生产环境和 SRG 类名编译。需要 Python 3.12+、NumPy、JDK 17 和本地游戏库。项目按 `MC_HOME`、`MC_PROFILE`、`IAF_JAR`、`CITADEL_JAR` 与 `JAVA17_HOME` 读取可选路径。默认在项目上一级的 `.minecraft` 内寻找同时具有上述两个依赖的 1.18.2 实例。Forge 库目录按 40.3.12 和 20220404.173914 组织，切换游戏版本需要重新核对 API。依赖 JAR 由使用者另备，不随源码发布。

```powershell
uv venv --python 3.12 .work\venv
uv pip install --python .work\venv\Scripts\python.exe -r requirements.txt
$py = '.\.work\venv\Scripts\python.exe'
& $py tools\build.py
```

只编译单版本可传参数：`python -B tools/build.py --block`（仅方块版）或 `python -B tools/build.py --sculpt`（仅写实版）。

## 重新生成模型与贴图

```powershell
& $py atelier\patina.py
& $py atelier\pack.py
& $py atelier\export.py
& $py atelier\viewer.py
& $py block\ship.py
& $py tools\build.py
```

`block/ship.py` 输出方块版 JAR 所需的美术资源、Blockbench 工程、GLB 和展厅。修改方块造型请编辑 `block/cranium.py`、`block/frame.py` 或 `block/flight.py`。写实版模型由 `atelier/animal.py` 组装。外观代码依靠原模组的命名关节，通用编辑器中的模型是独立导出件，不自动回写运行时网格。

在 Blender 5.2 中可按下列方式重建三套写实展示场景（请按本机路径调整可执行文件位置）：

```powershell
foreach ($kind in 'fire','ice','lightning') {
    & 'D:\blender\blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 --python atelier/blender_stage.py -- $kind --width 2240 --samples 52 --save --no-render
}
```

## 打包发布件

在项目根目录运行 `python -B tools/package_release.py`，会用正式文件清单生成方块版、写实版和源码三个 ZIP，回读校验并更新 `dist/SHA256SUMS.txt`（追加 `src` 可只打包源码）。

Blockbench 工程按照 [BBModel 格式说明](https://blockbench.net/wiki/docs/bbmodel/) 和 [Minecraft 美术指南](https://blockbench.net/wiki/guides/minecraft-style-guide/) 生成。本仓库与发布物不包含冰火传说、Citadel 或 Minecraft 的 JAR、原模型、原动画文件或游戏材质。

---

## 开源协议 · License

本项目采用**代码与美术资源分离的双重许可**（详见 [LICENSE](LICENSE)）：

- **源代码**（Java 模组代码、Python 建模/构建脚本与离线展厅前端）：**[MIT License](LICENSE)**
- **原创 3D 模型、烘焙网格与贴图素材**（`.twm`、`.png`、`.bbmodel`、`.blend`、`.glb` 及展示图）：**[CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享 4.0）](https://creativecommons.org/licenses/by-nc-sa/4.0/)**
