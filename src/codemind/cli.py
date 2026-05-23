#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
命令行接口模块
"""

import os
import sys
import json
import click
from pathlib import Path

from .core import CodeGraphBuilder
from .visualizer import GraphVisualizer


@click.group()
@click.version_option(version="1.0.0", prog_name="codemind")
def cli():
    """🧠 CodeMind - 智能代码知识图谱可视化工具
    
    将代码库转换为交互式知识图谱，帮助开发者快速理解项目结构。
    
    示例:
        codemind init ./my-project
        codemind visualize
        codemind search "function_name"
    """
    pass


@cli.command()
@click.argument('project_path', type=click.Path(exists=True), default='.')
@click.option('--output', '-o', help='输出目录', default=None)
@click.option('--verbose', '-v', is_flag=True, help='显示详细信息')
def init(project_path, output, verbose):
    """初始化并构建知识图谱
    
    PROJECT_PATH: 项目路径 (默认为当前目录)
    """
    try:
        builder = CodeGraphBuilder(project_path, output)
        success = builder.build(verbose=verbose)
        
        if success:
            click.echo(click.style("\n🎉 知识图谱构建成功!", fg='green', bold=True))
            click.echo(f"\n📊 统计信息:")
            stats = builder.get_stats()
            click.echo(f"   节点总数: {stats['total_nodes']}")
            click.echo(f"   关系总数: {stats['total_edges']}")
            click.echo(f"\n🌐 语言分布:")
            for lang, count in stats['languages'].items():
                click.echo(f"   {lang}: {count} 个节点")
            
            # 提示下一步
            click.echo(f"\n💡 提示: 运行 'codemind visualize' 生成交互式可视化")
        else:
            click.echo(click.style("\n❌ 构建失败", fg='red'))
            sys.exit(1)
            
    except Exception as e:
        click.echo(click.style(f"\n❌ 错误: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--input', '-i', 'input_file', help='知识图谱 JSON 文件路径', 
              default='.codemind/knowledge_graph.json')
@click.option('--output', '-o', help='输出 HTML 文件路径', default='codemind_visualization.html')
def visualize(input_file, output):
    """生成交互式可视化 HTML
    
    基于知识图谱数据生成交互式可视化页面
    """
    try:
        # 如果输入是相对路径，尝试从当前目录或项目目录查找
        if not os.path.isabs(input_file):
            possible_paths = [
                input_file,
                os.path.join('.codemind', 'knowledge_graph.json'),
                os.path.join(os.getcwd(), '.codemind', 'knowledge_graph.json')
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    input_file = path
                    break
        
        if not os.path.exists(input_file):
            click.echo(click.style(f"❌ 找不到知识图谱文件: {input_file}", fg='red'))
            click.echo("请先运行: codemind init <项目路径>")
            sys.exit(1)
        
        click.echo(f"📂 正在加载知识图谱: {input_file}")
        
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        click.echo(f"📊 项目: {data.get('project_name', 'Unknown')}")
        click.echo(f"   节点: {len(data.get('nodes', []))}")
        click.echo(f"   关系: {len(data.get('edges', []))}")
        
        visualizer = GraphVisualizer(data)
        output_path = visualizer.generate_html(output)
        
        click.echo(click.style(f"\n✅ 可视化已生成: {output_path}", fg='green', bold=True))
        click.echo(f"\n🌐 请在浏览器中打开查看")
        
    except Exception as e:
        click.echo(click.style(f"\n❌ 错误: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('query')
@click.option('--type', '-t', 'node_type', help='节点类型过滤 (function/class/method)')
@click.option('--project', '-p', help='项目路径', default='.')
def search(query, node_type, project):
    """搜索代码节点
    
    QUERY: 搜索关键词
    
    示例:
        codemind search "main"
        codemind search "auth" --type function
    """
    try:
        db_path = os.path.join(project, '.codemind', 'codemind.db')
        
        if not os.path.exists(db_path):
            click.echo(click.style(f"❌ 找不到数据库: {db_path}", fg='red'))
            click.echo("请先运行: codemind init")
            sys.exit(1)
        
        builder = CodeGraphBuilder(project)
        results = builder.search(query, node_type)
        
        if not results:
            click.echo(f"🔍 未找到匹配 '{query}' 的结果")
            return
        
        click.echo(click.style(f"\n🔍 找到 {len(results)} 个匹配结果:\n", fg='green'))
        
        for i, node in enumerate(results[:20], 1):  # 最多显示20个
            click.echo(f"{i}. {click.style(node['name'], fg='cyan', bold=True)}")
            click.echo(f"   类型: {node['node_type']}")
            click.echo(f"   文件: {node['file_path']}:{node['start_line']}")
            click.echo()
        
        if len(results) > 20:
            click.echo(f"... 还有 {len(results) - 20} 个结果")
            
    except Exception as e:
        click.echo(click.style(f"\n❌ 错误: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('project_path', type=click.Path(exists=True), default='.')
def stats(project_path):
    """显示项目统计信息
    
    PROJECT_PATH: 项目路径 (默认为当前目录)
    """
    try:
        json_path = os.path.join(project_path, '.codemind', 'knowledge_graph.json')
        
        if not os.path.exists(json_path):
            click.echo(click.style("❌ 知识图谱不存在，请先运行: codemind init", fg='red'))
            sys.exit(1)
        
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        stats_data = data.get('stats', {})
        
        click.echo(click.style("\n📊 项目统计信息\n", fg='green', bold=True))
        click.echo(f"项目名称: {data.get('project_name', 'Unknown')}")
        click.echo(f"项目路径: {data.get('project_path', 'Unknown')}")
        click.echo()
        click.echo(f"总节点数: {click.style(str(stats_data.get('total_nodes', 0)), fg='cyan')}")
        click.echo(f"总关系数: {click.style(str(stats_data.get('total_edges', 0)), fg='cyan')}")
        click.echo()
        
        click.echo(click.style("语言分布:", fg='yellow'))
        for lang, count in stats_data.get('languages', {}).items():
            bar = '█' * int(count / max(stats_data.get('languages', {}).values()) * 30)
            click.echo(f"  {lang:12} {bar} {count}")
        
    except Exception as e:
        click.echo(click.style(f"\n❌ 错误: {e}", fg='red'))
        sys.exit(1)


@cli.command()
def languages():
    """显示支持的语言"""
    click.echo(click.style("\n🌐 支持的语言\n", fg='green', bold=True))
    
    languages = [
        ('Python', '.py', '🐍'),
        ('JavaScript', '.js', '📜'),
        ('TypeScript', '.ts/.tsx', '📘'),
        ('Go', '.go', '🐹'),
        ('Rust', '.rs', '🦀'),
        ('Java', '.java', '☕'),
    ]
    
    for name, ext, icon in languages:
        click.echo(f"  {icon} {name:15} ({ext})")
    
    click.echo()


def main():
    """主入口函数"""
    cli()


if __name__ == '__main__':
    main()
