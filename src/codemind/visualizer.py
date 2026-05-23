#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化模块 - 生成交互式知识图谱 HTML
"""

import os
import json
from typing import Dict, List, Any, Optional


class GraphVisualizer:
    """知识图谱可视化器"""
    
    def __init__(self, graph_data: Dict[str, Any]):
        self.data = graph_data
        self.template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    
    def generate_html(self, output_path: Optional[str] = None) -> str:
        """生成 HTML 可视化文件"""
        if output_path is None:
            output_path = 'codemind_visualization.html'
        
        # 准备数据
        nodes_data = self._prepare_nodes()
        edges_data = self._prepare_edges()
        
        html_content = self._render_template(nodes_data, edges_data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_path
    
    def _prepare_nodes(self) -> List[Dict]:
        """准备节点数据"""
        nodes = []
        for node in self.data.get('nodes', []):
            # 根据类型分配颜色
            color = self._get_node_color(node.get('type', ''))
            
            nodes.append({
                'id': node['id'],
                'name': node['name'],
                'type': node['type'],
                'language': node.get('language', ''),
                'file': node.get('file', ''),
                'line': node.get('line', 0),
                'color': color,
                'radius': self._get_node_radius(node.get('type', ''))
            })
        return nodes
    
    def _prepare_edges(self) -> List[Dict]:
        """准备边数据"""
        edges = []
        for edge in self.data.get('edges', []):
            edges.append({
                'source': edge['source'],
                'target': edge['target'],
                'type': edge.get('type', 'unknown')
            })
        return edges
    
    def _get_node_color(self, node_type: str) -> str:
        """根据节点类型获取颜色"""
        color_map = {
            'function': '#4CAF50',    # 绿色
            'class': '#2196F3',       # 蓝色
            'method': '#8BC34A',      # 浅绿
            'variable': '#FFC107',    # 黄色
            'import': '#9E9E9E',      # 灰色
            'module': '#FF9800',      # 橙色
            'interface': '#9C27B0',   # 紫色
            'enum': '#00BCD4',        # 青色
        }
        return color_map.get(node_type, '#757575')
    
    def _get_node_radius(self, node_type: str) -> int:
        """根据节点类型获取半径"""
        radius_map = {
            'module': 25,
            'class': 20,
            'interface': 20,
            'function': 15,
            'method': 15,
            'variable': 10,
            'import': 8,
        }
        return radius_map.get(node_type, 12)
    
    def _render_template(self, nodes: List[Dict], edges: List[Dict]) -> str:
        """渲染 HTML 模板"""
        nodes_json = json.dumps(nodes, ensure_ascii=False)
        edges_json = json.dumps(edges, ensure_ascii=False)
        project_name = self.data.get('project_name', 'CodeMind Project')
        
        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{project_name} - CodeMind 知识图谱</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #fff;
            overflow: hidden;
        }}
        
        .header {{
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            height: 60px;
            background: rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(10px);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 20px;
            z-index: 1000;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        .header h1 {{
            font-size: 20px;
            font-weight: 600;
            background: linear-gradient(90deg, #00d4ff, #7b2cbf);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        
        .stats {{
            display: flex;
            gap: 20px;
            font-size: 14px;
            color: #aaa;
        }}
        
        .stats span {{
            color: #fff;
            font-weight: 600;
        }}
        
        .search-box {{
            position: fixed;
            top: 80px;
            left: 20px;
            z-index: 1000;
        }}
        
        .search-box input {{
            width: 280px;
            padding: 12px 16px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.4);
            color: #fff;
            font-size: 14px;
            outline: none;
            transition: all 0.3s;
        }}
        
        .search-box input:focus {{
            border-color: #00d4ff;
            box-shadow: 0 0 0 3px rgba(0, 212, 255, 0.2);
        }}
        
        .search-box input::placeholder {{
            color: #666;
        }}
        
        #graph {{
            width: 100vw;
            height: 100vh;
        }}
        
        .node {{
            cursor: pointer;
            transition: all 0.3s;
        }}
        
        .node:hover {{
            filter: brightness(1.3);
        }}
        
        .node-label {{
            font-size: 12px;
            fill: #fff;
            pointer-events: none;
            text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
        }}
        
        .link {{
            stroke: rgba(255, 255, 255, 0.2);
            stroke-width: 1;
        }}
        
        .sidebar {{
            position: fixed;
            right: -400px;
            top: 60px;
            bottom: 0;
            width: 400px;
            background: rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(20px);
            border-left: 1px solid rgba(255, 255, 255, 0.1);
            padding: 20px;
            overflow-y: auto;
            transition: right 0.3s ease;
            z-index: 999;
        }}
        
        .sidebar.active {{
            right: 0;
        }}
        
        .sidebar h3 {{
            font-size: 18px;
            margin-bottom: 16px;
            color: #00d4ff;
        }}
        
        .sidebar .info-item {{
            margin-bottom: 12px;
            padding: 12px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 8px;
        }}
        
        .sidebar .info-label {{
            font-size: 12px;
            color: #888;
            margin-bottom: 4px;
        }}
        
        .sidebar .info-value {{
            font-size: 14px;
            color: #fff;
            word-break: break-all;
        }}
        
        .sidebar .code-block {{
            background: rgba(0, 0, 0, 0.5);
            border-radius: 8px;
            padding: 16px;
            margin-top: 16px;
            overflow-x: auto;
        }}
        
        .sidebar .code-block pre {{
            font-family: 'Fira Code', 'Consolas', monospace;
            font-size: 13px;
            line-height: 1.6;
            color: #e0e0e0;
            margin: 0;
        }}
        
        .legend {{
            position: fixed;
            bottom: 20px;
            left: 20px;
            background: rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(10px);
            border-radius: 12px;
            padding: 16px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        .legend h4 {{
            font-size: 14px;
            margin-bottom: 12px;
            color: #aaa;
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;
            font-size: 13px;
        }}
        
        .legend-color {{
            width: 12px;
            height: 12px;
            border-radius: 50%;
        }}
        
        .controls {{
            position: fixed;
            bottom: 20px;
            right: 20px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }}
        
        .control-btn {{
            width: 40px;
            height: 40px;
            border: none;
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(10px);
            color: #fff;
            font-size: 18px;
            cursor: pointer;
            transition: all 0.3s;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        .control-btn:hover {{
            background: rgba(0, 212, 255, 0.3);
            transform: scale(1.1);
        }}
        
        .close-btn {{
            position: absolute;
            top: 20px;
            right: 20px;
            width: 32px;
            height: 32px;
            border: none;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.1);
            color: #fff;
            font-size: 18px;
            cursor: pointer;
            transition: all 0.3s;
        }}
        
        .close-btn:hover {{
            background: rgba(255, 100, 100, 0.5);
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧠 CodeMind - {project_name}</h1>
        <div class="stats">
            <div>节点: <span>{len(nodes)}</span></div>
            <div>关系: <span>{len(edges)}</span></div>
        </div>
    </div>
    
    <div class="search-box">
        <input type="text" id="searchInput" placeholder="🔍 搜索函数、类、文件...">
    </div>
    
    <svg id="graph"></svg>
    
    <div class="sidebar" id="sidebar">
        <button class="close-btn" onclick="closeSidebar()">×</button>
        <h3>📄 节点详情</h3>
        <div id="nodeDetails"></div>
    </div>
    
    <div class="legend">
        <h4>图例</h4>
        <div class="legend-item">
            <div class="legend-color" style="background: #4CAF50;"></div>
            <span>函数 (Function)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #2196F3;"></div>
            <span>类 (Class)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #8BC34A;"></div>
            <span>方法 (Method)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #FF9800;"></div>
            <span>模块 (Module)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #9E9E9E;"></div>
            <span>导入 (Import)</span>
        </div>
    </div>
    
    <div class="controls">
        <button class="control-btn" onclick="zoomIn()">+</button>
        <button class="control-btn" onclick="zoomOut()">-</button>
        <button class="control-btn" onclick="resetZoom()">⟲</button>
    </div>
    
    <script>
        const nodes = {nodes_json};
        const edges = {edges_json};
        
        const width = window.innerWidth;
        const height = window.innerHeight;
        
        const svg = d3.select("#graph")
            .attr("width", width)
            .attr("height", height);
        
        // 添加缩放行为
        const g = svg.append("g");
        
        const zoom = d3.zoom()
            .scaleExtent([0.1, 4])
            .on("zoom", (event) => {{
                g.attr("transform", event.transform);
            }});
        
        svg.call(zoom);
        
        // 创建力导向图模拟
        const simulation = d3.forceSimulation(nodes)
            .force("link", d3.forceLink(edges).id(d => d.id).distance(100))
            .force("charge", d3.forceManyBody().strength(-300))
            .force("center", d3.forceCenter(width / 2, height / 2))
            .force("collision", d3.forceCollide().radius(d => d.radius + 10));
        
        // 绘制边
        const link = g.append("g")
            .selectAll("line")
            .data(edges)
            .enter().append("line")
            .attr("class", "link");
        
        // 绘制节点
        const node = g.append("g")
            .selectAll("g")
            .data(nodes)
            .enter().append("g")
            .attr("class", "node")
            .call(d3.drag()
                .on("start", dragstarted)
                .on("drag", dragged)
                .on("end", dragended))
            .on("click", (event, d) => showNodeDetails(d));
        
        // 节点圆形
        node.append("circle")
            .attr("r", d => d.radius)
            .attr("fill", d => d.color)
            .attr("stroke", "#fff")
            .attr("stroke-width", 2)
            .attr("stroke-opacity", 0.5);
        
        // 节点标签
        node.append("text")
            .attr("class", "node-label")
            .attr("dy", d => d.radius + 15)
            .attr("text-anchor", "middle")
            .text(d => d.name.length > 15 ? d.name.substring(0, 15) + "..." : d.name);
        
        // 更新位置
        simulation.on("tick", () => {{
            link
                .attr("x1", d => d.source.x)
                .attr("y1", d => d.source.y)
                .attr("x2", d => d.target.x)
                .attr("y2", d => d.target.y);
            
            node.attr("transform", d => `translate(${{d.x}},${{d.y}})`);
        }});
        
        // 拖拽函数
        function dragstarted(event, d) {{
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
        }}
        
        function dragged(event, d) {{
            d.fx = event.x;
            d.fy = event.y;
        }}
        
        function dragended(event, d) {{
            if (!event.active) simulation.alphaTarget(0);
            d.fx = null;
            d.fy = null;
        }}
        
        // 显示节点详情
        function showNodeDetails(d) {{
            const sidebar = document.getElementById('sidebar');
            const details = document.getElementById('nodeDetails');
            
            details.innerHTML = `
                <div class="info-item">
                    <div class="info-label">名称</div>
                    <div class="info-value">${{d.name}}</div>
                </div>
                <div class="info-item">
                    <div class="info-label">类型</div>
                    <div class="info-value">${{d.type}}</div>
                </div>
                <div class="info-item">
                    <div class="info-label">语言</div>
                    <div class="info-value">${{d.language}}</div>
                </div>
                <div class="info-item">
                    <div class="info-label">文件</div>
                    <div class="info-value">${{d.file}}</div>
                </div>
                <div class="info-item">
                    <div class="info-label">行号</div>
                    <div class="info-value">第 ${{d.line}} 行</div>
                </div>
            `;
            
            sidebar.classList.add('active');
        }}
        
        function closeSidebar() {{
            document.getElementById('sidebar').classList.remove('active');
        }}
        
        // 缩放控制
        function zoomIn() {{
            svg.transition().call(zoom.scaleBy, 1.3);
        }}
        
        function zoomOut() {{
            svg.transition().call(zoom.scaleBy, 0.7);
        }}
        
        function resetZoom() {{
            svg.transition().call(zoom.transform, d3.zoomIdentity);
        }}
        
        // 搜索功能
        document.getElementById('searchInput').addEventListener('input', function(e) {{
            const query = e.target.value.toLowerCase();
            
            node.style('opacity', d => {{
                if (!query) return 1;
                return d.name.toLowerCase().includes(query) ? 1 : 0.1;
            }});
            
            link.style('opacity', d => {{
                if (!query) return 1;
                const sourceMatch = d.source.name.toLowerCase().includes(query);
                const targetMatch = d.target.name.toLowerCase().includes(query);
                return (sourceMatch || targetMatch) ? 1 : 0.1;
            }});
        }});
    </script>
</body>
</html>'''
        return html
