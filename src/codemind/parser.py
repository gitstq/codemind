#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码解析模块 - 使用 tree-sitter 解析多种编程语言
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum

# Tree-sitter 导入
try:
    from tree_sitter import Language, Parser, Tree, Node
    TREESITTER_AVAILABLE = True
except ImportError:
    TREESITTER_AVAILABLE = False


class NodeType(Enum):
    """节点类型枚举"""
    FUNCTION = "function"
    CLASS = "class"
    METHOD = "method"
    VARIABLE = "variable"
    IMPORT = "import"
    MODULE = "module"
    INTERFACE = "interface"
    ENUM = "enum"
    UNKNOWN = "unknown"


@dataclass
class CodeNode:
    """代码节点数据结构"""
    id: str
    name: str
    node_type: NodeType
    language: str
    file_path: str
    start_line: int
    end_line: int
    code: str = ""
    docstring: str = ""
    parent: Optional[str] = None
    children: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CodeEdge:
    """代码边数据结构"""
    source: str
    target: str
    edge_type: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class LanguageParser:
    """语言解析器基类"""
    
    def __init__(self, language_name: str):
        self.language_name = language_name
        self.parser = None
        self._init_parser()
    
    def _init_parser(self):
        """初始化 tree-sitter 解析器"""
        if not TREESITTER_AVAILABLE:
            return
        
        try:
            # 动态导入语言模块
            if self.language_name == "python":
                import tree_sitter_python as tspython
                language = Language(tspython.language())
            elif self.language_name == "javascript":
                import tree_sitter_javascript as tsjavascript
                language = Language(tsjavascript.language())
            elif self.language_name == "typescript":
                import tree_sitter_typescript as tstypescript
                language = Language(tstypescript.language_typescript())
            elif self.language_name == "go":
                import tree_sitter_go as tsgo
                language = Language(tsgo.language())
            elif self.language_name == "rust":
                import tree_sitter_rust as tsrust
                language = Language(tsrust.language())
            elif self.language_name == "java":
                import tree_sitter_java as tsjava
                language = Language(tsjava.language())
            else:
                return
            
            self.parser = Parser(language)
        except Exception as e:
            print(f"警告: 无法初始化 {self.language_name} 解析器: {e}")
            self.parser = None
    
    def parse(self, code: str, file_path: str) -> Tuple[List[CodeNode], List[CodeEdge]]:
        """解析代码并返回节点和边"""
        if not self.parser:
            return [], []
        
        try:
            tree = self.parser.parse(code.encode('utf-8'))
            root_node = tree.root_node
            
            nodes = []
            edges = []
            
            self._extract_nodes(root_node, code, file_path, nodes, edges, None)
            
            return nodes, edges
        except Exception as e:
            print(f"解析错误 {file_path}: {e}")
            return [], []
    
    def _extract_nodes(self, node: Any, code: str, file_path: str, 
                       nodes: List[CodeNode], edges: List[CodeEdge], 
                       parent_id: Optional[str]):
        """递归提取节点"""
        node_id = f"{file_path}:{node.start_point[0]}:{node.start_point[1]}"
        
        # 根据节点类型处理
        node_type = self._get_node_type(node)
        
        if node_type != NodeType.UNKNOWN:
            name = self._get_node_name(node, code)
            if name:
                code_node = CodeNode(
                    id=node_id,
                    name=name,
                    node_type=node_type,
                    language=self.language_name,
                    file_path=file_path,
                    start_line=node.start_point[0] + 1,
                    end_line=node.end_point[0] + 1,
                    code=self._get_node_code(node, code),
                    docstring=self._get_docstring(node, code),
                    parent=parent_id
                )
                nodes.append(code_node)
                
                if parent_id:
                    edges.append(CodeEdge(
                        source=parent_id,
                        target=node_id,
                        edge_type="contains"
                    ))
                
                parent_id = node_id
        
        # 递归处理子节点
        for child in node.children:
            self._extract_nodes(child, code, file_path, nodes, edges, parent_id)
    
    def _get_node_type(self, node: Any) -> NodeType:
        """获取节点类型"""
        type_map = {
            # Python
            'function_definition': NodeType.FUNCTION,
            'class_definition': NodeType.CLASS,
            'method_definition': NodeType.METHOD,
            'import_statement': NodeType.IMPORT,
            'import_from_statement': NodeType.IMPORT,
            # JavaScript/TypeScript
            'function_declaration': NodeType.FUNCTION,
            'class_declaration': NodeType.CLASS,
            'method_definition': NodeType.METHOD,
            'arrow_function': NodeType.FUNCTION,
            'import_statement': NodeType.IMPORT,
            'interface_declaration': NodeType.INTERFACE,
            'enum_declaration': NodeType.ENUM,
            # Go
            'function_declaration': NodeType.FUNCTION,
            'method_declaration': NodeType.METHOD,
            'type_declaration': NodeType.CLASS,
            'import_declaration': NodeType.IMPORT,
            # Rust
            'function_item': NodeType.FUNCTION,
            'impl_item': NodeType.CLASS,
            'struct_item': NodeType.CLASS,
            'enum_item': NodeType.ENUM,
            'use_declaration': NodeType.IMPORT,
            # Java
            'method_declaration': NodeType.METHOD,
            'class_declaration': NodeType.CLASS,
            'interface_declaration': NodeType.INTERFACE,
            'enum_declaration': NodeType.ENUM,
            'import_declaration': NodeType.IMPORT,
        }
        return type_map.get(node.type, NodeType.UNKNOWN)
    
    def _get_node_name(self, node: Any, code: str) -> Optional[str]:
        """获取节点名称"""
        try:
            for child in node.children:
                if child.type in ['identifier', 'type_identifier', 'property_identifier']:
                    return code[child.start_byte:child.end_byte]
        except:
            pass
        return None
    
    def _get_node_code(self, node: Any, code: str) -> str:
        """获取节点代码"""
        try:
            return code[node.start_byte:node.end_byte]
        except:
            return ""
    
    def _get_docstring(self, node: Any, code: str) -> str:
        """获取文档字符串"""
        try:
            for child in node.children:
                if child.type in ['string', 'comment', 'expression_statement']:
                    text = code[child.start_byte:child.end_byte]
                    if '"""' in text or "'''" in text or '/**' in text:
                        return text.strip('"\' \n')
        except:
            pass
        return ""


class CodeParser:
    """代码解析器主类"""
    
    # 支持的文件扩展名映射
    EXTENSION_MAP = {
        '.py': 'python',
        '.js': 'javascript',
        '.jsx': 'javascript',
        '.ts': 'typescript',
        '.tsx': 'typescript',
        '.go': 'go',
        '.rs': 'rust',
        '.java': 'java',
    }
    
    def __init__(self):
        self.parsers: Dict[str, LanguageParser] = {}
        self._init_parsers()
    
    def _init_parsers(self):
        """初始化所有语言解析器"""
        for lang in set(self.EXTENSION_MAP.values()):
            self.parsers[lang] = LanguageParser(lang)
    
    def get_language(self, file_path: str) -> Optional[str]:
        """根据文件路径获取语言类型"""
        ext = Path(file_path).suffix.lower()
        return self.EXTENSION_MAP.get(ext)
    
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否受支持"""
        return self.get_language(file_path) is not None
    
    def parse_file(self, file_path: str) -> Tuple[List[CodeNode], List[CodeEdge]]:
        """解析单个文件"""
        language = self.get_language(file_path)
        if not language:
            return [], []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                code = f.read()
            
            parser = self.parsers.get(language)
            if parser:
                return parser.parse(code, file_path)
        except Exception as e:
            print(f"读取文件错误 {file_path}: {e}")
        
        return [], []
    
    def parse_directory(self, directory: str, 
                       ignore_patterns: Optional[List[str]] = None) -> Tuple[List[CodeNode], List[CodeEdge]]:
        """解析整个目录"""
        if ignore_patterns is None:
            ignore_patterns = [
                'node_modules', '__pycache__', '.git', '.venv', 'venv',
                'dist', 'build', '.pytest_cache', '.mypy_cache',
                '.codegraph', '.codemind', '.understand-anything'
            ]
        
        all_nodes = []
        all_edges = []
        
        for root, dirs, files in os.walk(directory):
            # 过滤忽略的目录
            dirs[:] = [d for d in dirs if d not in ignore_patterns and not d.startswith('.')]
            
            for file in files:
                file_path = os.path.join(root, file)
                
                if self.is_supported(file_path):
                    nodes, edges = self.parse_file(file_path)
                    all_nodes.extend(nodes)
                    all_edges.extend(edges)
        
        return all_nodes, all_edges
