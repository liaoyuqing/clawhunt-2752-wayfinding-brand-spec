# Figma 页面「16 空间导视规范」

本目录提供 Figma 源文件 `2752-space-wayfinding.fig`（410,451 字节，fig-kiwi v101）与画板映射 `page-map.json`。打开源文件后只有 1 页 `16 空间导视规范`，页面顶层包含 15 个图版画板（10 种牌型 + 基础/色彩 + 视距字高 + 八方向箭头 + 楼层导览示例）与 8 个 `Arrow / *` 组件，节点统计为 FRAME 23、VECTOR 613、TEXT 901、GROUP 55、COMPONENT 8。

源文件由仓库内 15 个 SVG 经 OpenPencil 0.18.0 的 Figma Plugin API 兼容运行时导入生成；结构校验记录见 `docs/checks/figma-file.log`。本仓库的 SVG、规范正文、HTML 与 PDF 内容未因补交 `.fig` 而改动。

## 查看方式

1. Figma：`File → Import` 选择 `figma/2752-space-wayfinding.fig` 导入（作为草稿副本），打开后进入页面 `16 空间导视规范`。
2. 命令行核对：`openpencil info figma/2752-space-wayfinding.fig --json`、`openpencil tree figma/2752-space-wayfinding.fig --depth 1` 或 `openpencil eval figma/2752-space-wayfinding.fig -c "..."`。
3. 说明：已用 OpenPencil 0.18.0 CLI 解析校验页面、画板、组件与尺寸；未在 Figma Desktop 客户端内打开验证。

## 页面结构（`.fig` 内顶层节点）

页面名：`16 空间导视规范`；15 个画板按 4 列网格排布（x = 0 / 1720 / 3440 / 5160，y = 0 / 1340 / 3000 / 4340），默认 1600 × 1200，04 方向指示牌为 1600 × 1520。

| 序号 | 画板 / Frame 名称 | 尺寸 | 分组 |
| --- | --- | --- | --- |
| 00 | 导视层级体系 / Wayfinding Hierarchy | 1600×1200 | 基础 |
| 01 | 入口主标识 / Entrance Main Sign | 1600×1200 | 牌型 |
| 02 | 楼层总索引 / Floor Directory | 1600×1200 | 牌型 |
| 03 | 楼层平面导览图 / Floor Guide Map | 1600×1200 | 牌型 |
| 04 | 方向指示牌 / Directional Sign | 1600×1520 | 牌型 |
| 05 | 区域识别牌 / Zone Identification | 1600×1200 | 牌型 |
| 06 | 门牌 / Door Plate | 1600×1200 | 牌型 |
| 07 | 会议室牌 / Meeting Room Plate | 1600×1200 | 牌型 |
| 08 | 工位牌 / Workstation Plate | 1600×1200 | 牌型 |
| 09 | 公共设施牌 / Facility Sign | 1600×1200 | 牌型 |
| 10 | 提示与规定牌 / House Rules Sign | 1600×1200 | 牌型 |
| 11 | 视距与字高 / Viewing Distance | 1600×1200 | 基础 |
| 12 | 八方向箭头 / 8-Direction Arrows | 1600×1200 | 组件与示例 |
| 13 | 楼层导览图示例 / Floor Guide Example | 1600×1200 | 组件与示例 |
| 14 | 色彩材质与对比度 / Colour Material Contrast | 1600×1200 | 基础 |

画板名称与 `page-map.json` 一一对应；`page-map.json` 保持原样。

## 组件

页面顶层在 y = 5790 处有 8 个组件（上方有文本 `组件库 / Arrow · 8 方向箭头（100 × 100，Ink #10222E）`）：

| 组件名 | 位置 x / y | 尺寸 | 线色 |
| --- | --- | --- | --- |
| Arrow / N | 0 / 5790 | 100×100 | #10222E |
| Arrow / NE | 160 / 5790 | 100×100 | #10222E |
| Arrow / E | 320 / 5790 | 100×100 | #10222E |
| Arrow / SE | 480 / 5790 | 100×100 | #10222E |
| Arrow / S | 640 / 5790 | 100×100 | #10222E |
| Arrow / SW | 800 / 5790 | 100×100 | #10222E |
| Arrow / W | 960 / 5790 | 100×100 | #10222E |
| Arrow / NW | 1120 / 5790 | 100×100 | #10222E |

每个组件由 2 条 VECTOR 描边组成（stroke #10222E，线宽 12，比例与 `assets/arrows/arrows-8.svg` 的 8 个 symbol 一致）。

## 用 SVG 重建（可选）

若后续修改了 `assets/**/*.svg`，可在 Figma 手动重建画板，仍按 `page-map.json` 的顺序与尺寸放置：

1. 新建文件并重命名页面为 `16 空间导视规范`。
2. 按 `page-map.json` 的 `width` / `height` 创建 Frame，名称照上表。
3. 选中所属 Frame，用 Place image（Shift+Ctrl+K）导入对应 `assets/**.svg`，选择「作为矢量导入」。
4. 导入后检查文字层：中文应为可编辑文本；若被转曲，可退回 PNG 底图并保留 SVG 源文件。
5. 按下方样式表建立本地样式，替换导入颜色与字号，保证与 PDF 一致。

## 颜色样式

| 名称 | 色值 |
| --- | --- |
| Ink / 深墨蓝 | #10222E |
| Paper / 暖白 | #F6F2E9 |
| Brass / 铜金 | #C8A45C |
| Teal / 深青 | #1E5A66 |
| Stone / 浅石 | #E7E1D5 |
| Safety Red / 安全红 | #B3261E |

## 文字样式

| 样式 | 字体 | 字号 | 用途 |
| --- | --- | --- | --- |
| Sheet / Title | Microsoft YaHei Bold | 44 | 图版标题 |
| Sheet / Subtitle | Arial Medium | 13 | 英文副标题 |
| Sheet / Section | Microsoft YaHei Bold | 25 | 图版内分区 |
| Sheet / Body | Microsoft YaHei Regular | 11 | 说明文字 |
| Sheet / Caption | Microsoft YaHei Regular | 8 | 图注、尺寸注 |
| Sheet / Number | Arial Bold | 12 | 尺寸数字 |

## 交付与核对

- `.fig` 内 15 个画板与 `assets/signs/*.svg`、`assets/sheets/*.svg` 为同一套源数据生成；修改规范时先改数据与 Markdown，再重跑 `python scripts/build.py` 与 `python scripts/md2html.py`，用重生成的 SVG 更新 `.fig`，避免图版与正文不一致。
- 文本内容以 `spec/16-space-wayfinding-spec.md` 为准；完整结构校验记录在 `docs/checks/figma-file.log`（页面 1 个、画板 15 个、组件 8 个、尺寸与坐标逐项 PASS）。
