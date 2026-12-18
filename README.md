# 三相飞龙 · Triune Wyverns

**《冰火传说》纯客户端外观模组 · Minecraft Java 1.20.1 / Forge 47.x · v2.1.0**

以三种独立设计的单头双足飞龙——火龙「烬冠」、冰龙「霜冕」、雷龙「掣电」——替换《冰火传说》（Ice and Fire）的火龙、冰龙、雷龙以及摆放的龙头骨。零 Mixin、不改存档、不增减实体或物品，原有骑乘、战斗、驯服、成长与联机逻辑保持不变。

> *Client-side cosmetic wyvern overhaul for Ice and Fire: Dragons (MC 1.20.1 / Forge 47.x). Replaces Fire, Ice, and Lightning dragons and placed dragon skulls with three distinct bipedal wyvern models in both **Minecraft Block Edition** and **Realism Edition**, without Mixins or save-format changes.*

---

## 外观预览

游戏截图来自 1.18.2 方块版，使用原生光照。1.20.1 沿用同一套网格与贴图。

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

## 安装与卸载

1. 使用 **Minecraft Java 1.20.1** 和 **Java 17**。客户端测试使用 [Forge 47.4.28](https://files.minecraftforge.net/net/minecraftforge/forge/index_1.20.1.html)、[Ice and Fire 2.1.13 beta 5](https://modrinth.com/mod/ice-and-fire-dragons/version/EzN8KQYF) 和 [Citadel 2.6.3](https://modrinth.com/mod/citadel/version/lTAAe4sZ)。
2. 关闭游戏，移除旧版三相飞龙，保留冰火传说和 Citadel。下面两款 JAR **只选一个**放进客户端实例的 `mods` 文件夹。两版的模组 ID 均为 `triunewyverns`。
3. 服务端无需安装三相飞龙。卸载时关闭游戏并移除本模组的 JAR 即可。

| 版本 | 特点 | 1.20.1 构建产物 |
| --- | --- | --- |
| **Minecraft 方块版** | 512 × 512 像素贴图、镂空方块颅骨，适合原版画风 | `dist/Minecraft/TriuneWyverns-MC-2.1.0-forge-1.20.1.jar` |
| **写实版** | 高面数雕塑网格、顶点染色、三档距离 LOD | `dist/Realism/TriuneWyverns-2.1.0-forge-1.20.1.jar` |

[GitHub Releases](https://github.com/kenny245/Triune-Wyverns/releases) 中的 [v2.0.0](https://github.com/kenny245/Triune-Wyverns/releases/tag/v2.0.0) 提供 **1.18.2** 的游戏 JAR、离线 3D 展厅和可编辑工程。使用 1.20.1 时请核对文件名末尾的 `forge-1.20.1.jar`，也可以按下文自行构建。

### 技术特性

- **零 Mixin、纯客户端注册**：在 `InterModEnqueueEvent` 阶段接管冰火三条龙与龙头骨渲染器，保留宿主的 `TabulaModel` 动画器、乘客渲染、旗帜和雷电效果。
- **自定义 `.twm`（TWV2）多骨骼蒙皮网格**：支持最多 8 骨骼权重融合、3 档距离 LOD、双面翼膜动态重算法线。
- **游戏状态全联动**：自动响应 1~5 阶龙龄角冠生长、雌雄二态、4 种鳞色、8 种龙甲着色、吐息口腔内发光、骑乘背棘自动避让、腕爪接地 IK、睡姿龙头防陷地以及倒地/骷髅形态翼指贴地限位。

---

## 源码布局

| 路径 | 内容 |
| --- | --- |
| `src/main/java/wyverns` | Forge 客户端入口、渲染器、关节变换、翼膜插值和头骨 |
| `src/test/java/wyverns` | 使用游戏顶点缓冲区验证龙身与头骨的关节绑定和空间变换 |
| `src/main/resources` | 已烘焙的写实网格（`.twm`）、贴图和模组描述 |
| `block` | Minecraft 方块版的分块造型、像素调色板、游戏资源和 Blockbench 导出器 |
| `atelier` | 原创写实雕塑、程序化纹理、展示动作、GLB、Blender 场景和离线展厅 |
| `tools` | 本机构建、原模组关节读取和交付打包脚本 |
| `docs/screenshots` | 无头实机测试与展厅截图 |

---

## 从已烘焙资源构建

仓库已包含两版网格和贴图。编译只需要 Python 3.11+、JDK 17 和安装好前置模组的 Forge 1.20.1 客户端。先启动一次游戏，让启动器准备好游戏库和 SRG 文件（`1.20.1-20230612.114412`）。脚本只读本地依赖。

项目默认在上一级目录的 `.minecraft` 中查找实例。可按实际情况设置以下变量，尤其是自定义实例名或同时安装多个 Forge 版本时。

| 环境变量 | 用途 |
| --- | --- |
| `MC_HOME` | 含 `libraries` 和 `versions` 的游戏根目录 |
| `MC_PROFILE` | `versions` 下的实例文件夹名称，例如 `1.20.1-forge-47.4.28` |
| `IAF_JAR`、`CITADEL_JAR` | 两个前置模组的完整文件路径。默认先查实例的 `mods`，再查游戏根目录的 `mods` |
| `JAVA17_HOME` | JDK 17 根目录。未指定时查找 `JAVA_HOME` 和 `PATH` |

```sh
python -B tools/build.py --test
```

默认编译两版。只构建方块版可加 `--block`，只构建写实版可加 `--sculpt`。`--test` 会在独立 JVM 中读取每个成品 JAR，检查三种龙及其头骨的顶点坐标、旋转、缩放和平移。省略该选项可跳过测试。

### 客户端检查

方块版和写实版均在 Forge 47.4.28 搭配 Citadel 2.6.3、Forge 47.2.0 搭配 Citadel 2.6.1 的客户端上测试，冰火传说均为 2.1.13 beta 5。

在游戏里对照幼龙、成年龙和骷髅，检查不同鳞色、穿甲、飞行及地面和挂墙头骨。按 F3+T 后，日志中应再次出现来自 `TriuneWyverns` 的三条 `Bound … skin to 49 animated joints`。如果出现 `Could not bind dragon skin`，对应龙种会退回冰火传说原渲染器。

Ice and Fire 2.1.13 beta 5 的 `LayerDragonEyes` 仍尝试读取大写的 `_Ground`，在仅安装它和 Citadel 时也可能打印 `NullPointerException: in is null`。三相飞龙读取小写的 `_ground`，眼睛和龙甲由新网格直接绘制。

## 重新生成模型与贴图

仅重新制作美术资源时需要安装建模依赖。以下示例使用 PowerShell 和 Python 3.12。

```powershell
uv venv --python 3.12 .work\venv
uv pip install --python .work\venv\Scripts\python.exe -r requirements.txt
$py = '.\.work\venv\Scripts\python.exe'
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
