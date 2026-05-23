#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
解析器测试
"""

import os
import tempfile
import unittest

from codemind.parser import CodeParser, CodeNode, CodeEdge


class TestCodeParser(unittest.TestCase):
    """测试代码解析器"""
    
    def setUp(self):
        self.parser = CodeParser()
    
    def test_get_language(self):
        """测试语言识别"""
        self.assertEqual(self.parser.get_language('test.py'), 'python')
        self.assertEqual(self.parser.get_language('test.js'), 'javascript')
        self.assertEqual(self.parser.get_language('test.ts'), 'typescript')
        self.assertEqual(self.parser.get_language('test.go'), 'go')
        self.assertEqual(self.parser.get_language('test.rs'), 'rust')
        self.assertEqual(self.parser.get_language('test.java'), 'java')
        self.assertIsNone(self.parser.get_language('test.unknown'))
    
    def test_is_supported(self):
        """测试文件支持检查"""
        self.assertTrue(self.parser.is_supported('test.py'))
        self.assertTrue(self.parser.is_supported('test.js'))
        self.assertFalse(self.parser.is_supported('test.txt'))
    
    def test_parse_python(self):
        """测试 Python 代码解析"""
        code = '''
def hello():
    """Say hello"""
    print("Hello")

class MyClass:
    def method(self):
        pass
'''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_path = f.name
        
        try:
            nodes, edges = self.parser.parse_file(temp_path)
            # 应该至少解析到一些节点
            self.assertIsInstance(nodes, list)
            self.assertIsInstance(edges, list)
        finally:
            os.unlink(temp_path)


if __name__ == '__main__':
    unittest.main()
