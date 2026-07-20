<p align="right">
  <strong>简体中文</strong> · <a href="./README_EN.md">English</a>
</p>

# 通用文件转换器（Universal File Converter）

[![Agent Skill](https://img.shields.io/badge/Agent-Skill-6f42c1)](./SKILL.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

一款可移植的开源 Agent Skill，帮助 AI 安全地检查、规划、转换并验证视频、音频、图片、文档、压缩包、结构化数据及专业格式。

它不是把所有格式硬塞进一个转换程序，而是根据文件类型、目标格式和本机能力，为 AI 选择合适的工具，并在转换前提示有损、版式、元数据及兼容性风险。

## 核心能力

- 转换前检查真实文件特征，不只相信扩展名。
- 自动发现本机可用的转换工具、编码器、插件和委托程序。
- 根据输入、输出和质量要求规划转换路线。
- 默认保留原文件，拒绝未经确认的覆盖与破坏性操作。
- 对有损压缩、布局变化、透明度、色彩、元数据和结构变化进行提示。
- 转换后验证输出，而不是只依据命令退出码判断成功。
- 支持单文件、批量处理和可审计的逐文件结果。

## 支持范围

| 类型 | 常用工具 | 典型任务 |
|---|---|---|
| 视频与音频 | FFmpeg、FFprobe | 转码、封装转换、压缩、抽取音频、调整分辨率 |
| 位图与矢量图 | ImageMagick、Inkscape | PNG/JPEG/WebP/AVIF 转换、缩放、SVG 渲染 |
| 文档、Office、PDF、电子书 | Pandoc、LibreOffice、Poppler、qpdf、Calibre | 文档导出、PDF 检查、电子书转换 |
| 压缩包与结构化数据 | 7-Zip、tar、Python | 解包、重打包、CSV/TSV/JSON/JSONL 转换 |
| 3D、CAD、字体与 GIS | Blender、Assimp、FreeCAD、FontForge、GDAL | 专业格式导入、导出和迁移 |

实际支持能力取决于操作系统、已安装软件、工具版本、编解码器和插件。对于专有、加密、损坏或受 DRM 保护的格式，本项目不会承诺无法保证的“万能转换”。

## 安装

使用 Skills CLI：

```bash
npx skills add https://github.com/30bewater/universal-file-converter --skill universal-file-converter
```

也可以克隆仓库，并将整个目录放入支持 Agent Skills 的客户端所使用的 skills 目录：

```bash
git clone https://github.com/30bewater/universal-file-converter.git
```

`agents/openai.yaml` 用于 OpenAI/Codex 的界面元数据；其他 Agent Skills 客户端可以忽略它，核心工作流不依赖该文件。

## 使用方式

安装后，直接用自然语言告诉 AI 需要处理的文件。例如：

```text
把这个 MOV 转成适合网页播放的 MP4，尽量保持画质并减小体积。
```

```text
将这个文件夹里的 PNG 批量转成 WebP，保留透明背景，先测试一张。
```

```text
把这份 DOCX 转成 PDF，转换后检查页数、字体和图片是否正常。
```

```text
先检查这份数据，再把 JSONL 转成 CSV；不要覆盖原文件。
```

Agent 会按照“检查 → 探测能力 → 规划 → 风险提示 → 转换 → 验证 → 报告”的流程执行。

## 自带工具

仓库附带一组 Python 3.10+ 脚本，用于提供可重复、可验证的基础能力：

```bash
# 检查输入文件
python scripts/inspect_file.py INPUT

# 查看本机可用的转换引擎
python scripts/probe_tools.py --text

# 规划转换路线，但不执行转换
python scripts/plan_conversion.py INPUT OUTPUT --text

# 转换 CSV、TSV、JSON、JSONL 或 NDJSON
python scripts/convert_structured.py INPUT OUTPUT

# 验证转换结果
python scripts/verify_output.py OUTPUT
```

除结构化数据转换外，大部分实际转换由系统中已安装的专业工具完成；Skill 负责安全地选择、调用并验证这些工具。

## 项目结构

```text
universal-file-converter/
├── SKILL.md                 # Agent 的核心工作流和触发说明
├── agents/openai.yaml       # 可选的 OpenAI/Codex 界面元数据
├── scripts/                 # 检查、探测、规划、转换和验证脚本
├── references/              # 按格式类别加载的详细参考资料
├── README.md                # 默认中文说明
└── README_EN.md             # English documentation
```

## 安全原则

- 默认不覆盖或删除源文件。
- 不绕过 DRM、密码、权限、数字签名或安全策略。
- 不在未经允许的情况下上传用户文件或安装软件。
- 对不受信任的文件、宏、外部资源和压缩包路径穿越保持警惕。
- 高价值转换应进行格式检查、内容抽样或渲染验证。

完整的 Agent 指令请参阅 [`SKILL.md`](./SKILL.md)，许可信息请参阅 [`LICENSE`](./LICENSE)，来源与致谢请参阅 [`NOTICE`](./NOTICE)。欢迎提交 Issue 和 Pull Request。
