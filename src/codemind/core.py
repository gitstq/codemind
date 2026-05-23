#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
核心模块 - 代码知识图谱构建器
"""

import os
import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import asdict

from .parser import CodeParser, CodeNode, CodeEdge


class CodeGraphBuilder:
    """代码知识图谱构建器"""
    
    def __init__(self, project_path: str, output_dir: Optional[str] = None):
        self.project_path = os.path.abspath(project_path)
        self.project_name = os.path.basename(self.project_path)
        
        if output_dir is None:
            self.output_dir = os.path.join(self.project_path, '.codemind')
        else:
            self.output_dir = os.path.abspath(output_dir)
        
        self.parser = CodeParser()
        self.nodes: List[CodeNode] = []
        self.edges: List[CodeEdge] = []
        self.db_path = os.path.join(self.output_dir, 'codemind.db')
        self.json_path = os.path.join(self.output_dir, 'knowledge_graph.json')
        
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
    
    def build(self, verbose: bool = True) -> bool:
        """构建知识图谱"""
        if verbose:
            print(f"🔍 正在分析项目: {self.project_name}")
            print(f"📁 项目路径: {self.project_path}")
        
        # 1. 解析代码
        if verbose:
            print("\n📄 正在解析代码文件...")
        
        self.nodes, self.edges = self.parser.parse_directory(self.project_path)
        
        if verbose:
            print(f"   ✓ 发现 {len(self.nodes)} 个代码节点")
            print(f"   ✓ 发现 {len(self.edges)} 个关系边")
        
        # 2. 分析依赖关系
        if verbose:
            print("\n🔗 正在分析依赖关系...")
        self._analyze_dependencies()
        
        # 3. 保存到数据库
        if verbose:
            print("\n💾 正在保存到数据库...")
        self._save_to_database()
        
        # 4. 导出 JSON
        if verbose:
            print("\n📤 正在导出 JSON...")
        self._export_json()
        
        if verbose:
            print(f"\n✅ 知识图谱构建完成!")
            print(f"   数据库: {self.db_path}")
            print(f"   JSON文件: {self.json_path}")
        
        return True
    
    def _analyze_dependencies(self):
        """分析代码间的依赖关系"""
        # 构建名称到节点的映射
        name_to_nodes: Dict[str, List[CodeNode]] = {}
        for node in self.nodes:
            if node.name:
                if node.name not in name_to_nodes:
                    name_to_nodes[node.name] = []
                name_to_nodes[node.name].append(node)
        
        # 分析函数调用关系
        for node in self.nodes:
            if node.node_type.value in ['function', 'method']:
                # 简单的调用分析：在代码中查找其他函数名
                for other_name, other_nodes in name_to_nodes.items():
                    if other_name != node.name and other_name in node.code:
                        for other_node in other_nodes:
                            if other_node.file_path != node.file_path or \
                               other_node.start_line != node.start_line:
                                self.edges.append(CodeEdge(
                                    source=node.id,
                                    target=other_node.id,
                                    edge_type='calls'
                                ))
    
    def _save_to_database(self):
        """保存到 SQLite 数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS nodes (
                id TEXT PRIMARY KEY,
                name TEXT,
                node_type TEXT,
                language TEXT,
                file_path TEXT,
                start_line INTEGER,
                end_line INTEGER,
                code TEXT,
                docstring TEXT,
                parent TEXT,
                children TEXT,
                dependencies TEXT,
                metadata TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS edges (
                source TEXT,
                target TEXT,
                edge_type TEXT,
                metadata TEXT,
                PRIMARY KEY (source, target, edge_type)
            )
        ''')
        
        # 清空旧数据
        cursor.execute('DELETE FROM nodes')
        cursor.execute('DELETE FROM edges')
        
        # 插入节点
        for node in self.nodes:
            cursor.execute('''
                INSERT INTO nodes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                node.id, node.name, node.node_type.value, node.language,
                node.file_path, node.start_line, node.end_line,
                node.code, node.docstring, node.parent,
                json.dumps(node.children), json.dumps(node.dependencies),
                json.dumps(node.metadata)
            ))
        
        # 插入边
        for edge in self.edges:
            cursor.execute('''
                INSERT OR IGNORE INTO edges VALUES (?, ?, ?, ?)
            ''', (edge.source, edge.target, edge.edge_type, json.dumps(edge.metadata)))
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_nodes_type ON nodes(node_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_nodes_language ON nodes(language)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_nodes_file ON nodes(file_path)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target)')
        
        conn.commit()
        conn.close()
    
    def _export_json(self):
        """导出为 JSON 格式"""
        data = {
            'project_name': self.project_name,
            'project_path': self.project_path,
            'stats': {
                'total_nodes': len(self.nodes),
                'total_edges': len(self.edges),
                'languages': {}
            },
            'nodes': [],
            'edges': []
        }
        
        # 统计语言分布
        lang_count = {}
        for node in self.nodes:
            lang = node.language
            lang_count[lang] = lang_count.get(lang, 0) + 1
        data['stats']['languages'] = lang_count
        
        # 转换节点
        for node in self.nodes:
            node_dict = {
                'id': node.id,
                'name': node.name,
                'type': node.node_type.value,
                'language': node.language,
                'file': node.file_path,
                'line': node.start_line,
                'end_line': node.end_line,
                'code': node.code[:500] if node.code else '',  # 限制代码长度
                'docstring': node.docstring,
                'parent': node.parent
            }
            data['nodes'].append(node_dict)
        
        # 转换边
        for edge in self.edges:
            edge_dict = {
                'source': edge.source,
                'target': edge.target,
                'type': edge.edge_type
            }
            data['edges'].append(edge_dict)
        
        with open(self.json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def search(self, query: str, node_type: Optional[str] = None) -> List[Dict]:
        """搜索代码节点"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        sql = 'SELECT * FROM nodes WHERE name LIKE ?'
        params = [f'%{query}%']
        
        if node_type:
            sql += ' AND node_type = ?'
            params.append(node_type)
        
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取项目统计信息"""
        stats = {
            'project_name': self.project_name,
            'total_nodes': len(self.nodes),
            'total_edges': len(self.edges),
            'languages': {},
            'node_types': {}
        }
        
        for node in self.nodes:
            # 语言统计
            lang = node.language
            stats['languages'][lang] = stats['languages'].get(lang, 0) + 1
            
            # 节点类型统计
            node_type = node.node_type.value
            stats['node_types'][node_type] = stats['node_types'].get(node_type, 0) + 1
        
        return stats
