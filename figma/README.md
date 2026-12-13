# Figma 页面「16 空间导视规范」

本目录给出 Figma 页面的画板映射与导入步骤。仓库不包含 `.fig` 二进制文件，交付的是可直接导入 Figma 的 SVG 图版（矢量、文字可编辑）与规范 PDF。

## 页面结构

- 页面名：`16 空间导视规范`（与需求一致）
- 画板：15 个，名称与 `page-map.json` 一致；默认 1600 × 1200，04 方向指示牌为 1600 × 1520。
- 分组：`00 基础`（00、11、14）、`01 牌型`（01–10）、`02 组件与示例`（12、13）。

## 导入步骤

1. 在 Figma 新建文件，重命名页面为 `16 空间导视规范`。
2. 按 `page-map.json` 的 `width`/`height` 创建 Frame，命名如 `01 入口主标识 / Entrance Main Sign`。
3. 选中 Frame，使用 Place image（Shift+Ctrl+K）导入对应 `assets/**.svg`，选择「作为矢量导入」。
4. 导入后检查文字层：中文应为可编辑文本；若被转曲，改用同目录 PNG 作为底图并保留 SVG 源文件。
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

## 组件

- 箭头：`assets/arrows/arrows-8.svg` 含 `arrow-n/ne/e/se/s/sw/w/nw` 8 个 symbol；在 Figma 中作为 8 个 Component，命名 `Arrow / N` 等，统一 100×100，颜色绑定 Ink。
- 层级标签：`L1`–`L4` 做成 4 个文本 Component，字号 22–30，铜金或深墨蓝。
- 安装高度示意：可作为 Component 复用，尺寸线跟随牌型高度调整。

## 交付与核对

- Figma 页面完成后，导出 PDF 与 `docs/spec/16-space-wayfinding-spec.pdf` 对照，逐页核对 15 张图版。
- 文本内容以 `spec/16-space-wayfinding-spec.md` 为准；修改先改数据与 Markdown，再重跑 `python scripts/build.py` 与 `python scripts/md2html.py`，避免图版与正文不一致。

