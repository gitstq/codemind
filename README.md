<div align="center">

# 🧠 CodeMind

**智能代码知识图谱可视化工具**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="简体中文"></a>
## 🎉 项目介绍

**CodeMind** 是一款轻量级、零配置的代码知识图谱可视化工具，专为中文开发者优化。它能够自动分析代码库结构，提取函数、类、方法等代码元素，并构建美观的交互式知识图谱，帮助开发者快速理解项目架构。

### 灵感来源

在大型项目中，新成员往往需要花费大量时间阅读代码才能理解项目结构。CodeMind 借鉴了 [CodeGraph](https://github.com/colbymchenry/codegraph) 和 [Understand-Anything](https://github.com/Lum1104/Understand-Anything) 的理念，但更加轻量、易用，专为中文开发者打造。

### 自研差异化亮点

- 🚀 **真正零配置** - 一条命令即可生成知识图谱，无需繁琐配置
- 🌐 **中文原生体验** - 从文档到界面，全程中文友好
- ⚡ **极速索引引擎** - 基于 tree-sitter 的高性能代码解析
- 🎨 **精美可视化** - D3.js 驱动的交互式力导向图
- 🔍 **智能语义搜索** - 快速定位代码节点
- 📦 **纯本地运行** - 无需联网，保护代码隐私

---

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🐍 **多语言支持** | Python、JavaScript、TypeScript、Go、Rust、Java |
| 📊 **自动分析** | 自动提取函数、类、方法、导入关系 |
| 🕸️ **可视化图谱** | 交互式力导向图，支持拖拽、缩放、搜索 |
| 💾 **本地存储** | SQLite 数据库存储，JSON 导出 |
| 🔎 **代码搜索** | 支持按名称、类型搜索代码节点 |
| 📈 **统计报告** | 项目语言分布、节点统计 |

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- pip

### 安装

```bash
pip install codemind
```

### 快速使用

```bash
# 1. 进入项目目录
cd your-project

# 2. 初始化并构建知识图谱
codemind init

# 3. 生成交互式可视化页面
codemind visualize

# 4. 在浏览器中打开生成的 HTML 文件
```

### 完整命令示例

```bash
# 初始化指定项目
codemind init ./my-project

# 显示详细信息
codemind init . -v

# 搜索代码节点
codemind search "function_name"
codemind search "auth" --type function

# 查看项目统计
codemind stats

# 查看支持的语言
codemind languages
```

---

## 📖 详细使用指南

### 初始化知识图谱

```bash
$ codemind init ./my-project -v
🔍 正在分析项目: my-project
📁 项目路径: /path/to/my-project

📄 正在解析代码文件...
   ✓ 发现 156 个代码节点
   ✓ 发现 89 个关系边

🔗 正在分析依赖关系...

💾 正在保存到数据库...

📤 正在导出 JSON...

✅ 知识图谱构建完成!
   数据库: /path/to/my-project/.codemind/codemind.db
   JSON文件: /path/to/my-project/.codemind/knowledge_graph.json
```

### 可视化界面

生成的可视化页面包含：
- **力导向图** - 节点自动布局，支持拖拽
- **搜索框** - 实时过滤节点
- **侧边栏** - 点击节点查看详情
- **缩放控制** - 支持放大、缩小、重置
- **图例** - 不同类型节点颜色标识

### 支持的语言

| 语言 | 扩展名 | 解析能力 |
|------|--------|----------|
| 🐍 Python | .py | 函数、类、方法、导入 |
| 📜 JavaScript | .js, .jsx | 函数、类、方法、导入 |
| 📘 TypeScript | .ts, .tsx | 函数、类、接口、枚举 |
| 🐹 Go | .go | 函数、方法、结构体 |
| 🦀 Rust | .rs | 函数、结构体、枚举 |
| ☕ Java | .java | 类、方法、接口、枚举 |

---

## 💡 设计思路与迭代规划

### 技术选型原因

- **Python**: 生态丰富，开发效率高，适合工具类项目
- **tree-sitter**: 工业级代码解析器，支持多语言，性能优秀
- **SQLite**: 零配置数据库，单文件存储，便于分发
- **D3.js**: 强大的可视化库，力导向图效果出色
- **Click**: Python CLI 框架，使用简单，文档完善

### 后续功能迭代计划

- [ ] 支持更多语言 (C/C++, C#, Ruby, PHP)
- [ ] 函数调用链分析
- [ ] 代码复杂度分析
- [ ] 导出多种格式 (PNG, SVG, PDF)
- [ ] VS Code 插件
- [ ] Web 版本

### 社区贡献方向

- 提交 Bug 报告和功能建议
- 完善语言解析器
- 改进可视化效果
- 编写文档和教程

---

## 📦 打包与部署指南

### 开发环境搭建

```bash
# 克隆仓库
git clone https://github.com/gitstq/codemind.git
cd codemind

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e .

# 运行测试
pytest
```

### 打包发布

```bash
# 安装打包工具
pip install build twine

# 构建包
python -m build

# 上传到 PyPI
twine upload dist/*
```

---

## 🤝 贡献指南

### 提交 PR

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 代码规范

- 遵循 PEP 8 规范
- 添加必要的注释和文档字符串
- 编写单元测试
- 提交信息使用 Angular 规范

### Issue 反馈

- 使用模板描述问题
- 提供复现步骤
- 附上环境信息

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

<a name="english"></a>
## English

### Introduction

**CodeMind** is a lightweight, zero-config code knowledge graph visualization tool optimized for Chinese developers. It automatically analyzes codebases, extracts functions, classes, methods, and builds beautiful interactive knowledge graphs to help developers quickly understand project architecture.

### Features

- 🚀 **Zero Configuration** - Generate knowledge graphs with one command
- 🌐 **Chinese Native** - Chinese-friendly documentation and interface
- ⚡ **High Performance** - Tree-sitter based code parsing
- 🎨 **Beautiful Visualization** - D3.js powered interactive force-directed graph
- 🔍 **Smart Search** - Quick code node location
- 📦 **Pure Local** - No internet required, protects code privacy

### Quick Start

```bash
pip install codemind
codemind init ./my-project
codemind visualize
```

### Supported Languages

- 🐍 Python
- 📜 JavaScript / TypeScript
- 🐹 Go
- 🦀 Rust
- ☕ Java

---

<a name="繁體中文"></a>
## 繁體中文

### 項目介紹

**CodeMind** 是一款輕量級、零配置的代碼知識圖譜可視化工具，專為中文開發者優化。它能夠自動分析代碼庫結構，提取函數、類、方法等代碼元素，並構建美觀的交互式知識圖譜，幫助開發者快速理解項目架構。

### 核心特性

- 🚀 **真正零配置** - 一條命令即可生成知識圖譜
- 🌐 **中文原生體驗** - 從文檔到界面，全程中文友好
- ⚡ **極速索引引擎** - 基於 tree-sitter 的高性能代碼解析
- 🎨 **精美可視化** - D3.js 驅動的交互式力導向圖
- 🔍 **智能語義搜索** - 快速定位代碼節點
- 📦 **純本地運行** - 無需聯網，保護代碼隱私

### 快速開始

```bash
pip install codemind
codemind init ./my-project
codemind visualize
```

### 支持語言

- 🐍 Python
- 📜 JavaScript / TypeScript
- 🐹 Go
- 🦀 Rust
- ☕ Java

---

<div align="center">

**Made with ❤️ by gitstq**

</div>
