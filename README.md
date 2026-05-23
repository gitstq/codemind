# 🧠 CodeMind

智能代码知识图谱可视化工具 - 将代码库转换为交互式知识图谱

## 简介

CodeMind 是一个轻量级、零配置的代码知识图谱可视化工具，专为中文开发者优化。它可以自动分析代码库结构，提取函数、类、方法等代码元素，并构建可视化的知识图谱，帮助开发者快速理解项目架构。

## 特性

- 🚀 **零配置开箱即用** - 无需复杂安装，单文件运行
- 🌐 **中文原生支持** - 专为中文开发者优化的文档和界面
- ⚡ **极速索引** - 基于 tree-sitter 的高性能代码解析
- 🎨 **美观可视化** - 使用 D3.js 构建交互式知识图谱
- 🔍 **智能搜索** - 支持代码节点搜索和定位
- 🌈 **多语言支持** - 支持 Python、JavaScript、TypeScript、Go、Rust、Java

## 快速开始

### 安装

```bash
pip install codemind
```

### 使用

```bash
# 初始化并构建知识图谱
codemind init ./my-project

# 生成交互式可视化
codemind visualize

# 搜索代码节点
codemind search "function_name"

# 查看统计信息
codemind stats
```

## 开发

```bash
# 克隆仓库
git clone https://github.com/gitstq/codemind.git
cd codemind

# 安装开发依赖
pip install -e .

# 运行测试
pytest
```

## 许可证

MIT License
