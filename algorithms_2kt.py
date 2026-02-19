import collections
import graphviz
import networkx as nx
import matplotlib.pyplot as plt
from typing import List, Set, Dict, Tuple, Optional

class DependencyGraph:
    def __init__(self):
        self.graph = {}
        self.weights = {}  
    
    def add_component(self, name: str):
        """Добавляет компонент в граф"""
        if name not in self.graph:
            self.graph[name] = []
    
    def add_dependency(self, from_component: str, to_component: str, weight: int = 1):
        """Добавляет зависимость между компонентами"""
        if from_component not in self.graph:
            self.add_component(from_component)
        if to_component not in self.graph:
            self.add_component(to_component)
        
        self.graph[from_component].append(to_component)
        self.weights[(from_component, to_component)] = weight
    
    def is_acyclic(self) -> bool:
        """Проверяет, является ли граф ацикличным"""
        try:
            self.get_topological_order()
            return True
        except ValueError:
            return False
    
    def get_topological_order(self) -> List[str]:
        """Возвращает топологический порядок или вызывает исключение при наличии цикла"""
        in_degree = {node: 0 for node in self.graph}
        
        for node in self.graph:
            for neighbor in self.graph[node]:
                in_degree[neighbor] += 1
        
        queue = collections.deque([node for node in self.graph if in_degree[node] == 0])
        topological_order = []
        
        while queue:
            current = queue.popleft()
            topological_order.append(current)
            
            for neighbor in self.graph[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        if len(topological_order) != len(self.graph):
            raise ValueError("Обнаружен цикл в графе зависимостей")
        
        return topological_order
    
    def get_critical_path(self) -> List[str]:
        """Находит критический путь в ацикличном графе"""
        if not self.is_acyclic():
            raise ValueError("Критический путь можно найти только для ацикличного графа")
        
        topo_order = self.get_topological_order()
        dist = {node: 0 for node in self.graph}
        prev = {node: None for node in self.graph}

        for node in topo_order:
            for neighbor in self.graph[node]:
                weight = self.weights.get((node, neighbor), 1)
                if dist[neighbor] < dist[node] + weight:
                    dist[neighbor] = dist[node] + weight
                    prev[neighbor] = node
        
        end_node = max(dist, key=dist.get)
        
        path = []
        current = end_node
        while current is not None:
            path.append(current)
            current = prev[current]
        
        return path[::-1]
    
    def visualize_with_graphviz(self, filename: str = "dependencies"):
        """Визуализирует граф с помощью Graphviz"""
        dot = graphviz.Digraph(comment='Dependency Graph')
        
        for node in self.graph:
            dot.node(node)

        for from_node in self.graph:
            for to_node in self.graph[from_node]:
                weight = self.weights.get((from_node, to_node), 1)
                dot.edge(from_node, to_node, label=str(weight))
        
        dot.render(filename, view=True, format='png')
    
    def visualize_with_networkx(self):
        """Визуализирует граф с помощью NetworkX и Matplotlib"""
        G = nx.DiGraph()
        
        for from_node in self.graph:
            for to_node in self.graph[from_node]:
                weight = self.weights.get((from_node, to_node), 1)
                G.add_edge(from_node, to_node, weight=weight)
        
        pos = nx.spring_layout(G)
        plt.figure(figsize=(12, 8))
        
        nx.draw_networkx_nodes(G, pos, node_size=2000, node_color='lightblue')
        nx.draw_networkx_edges(G, pos, edge_color='gray', arrows=True, arrowsize=20)
        nx.draw_networkx_labels(G, pos, font_size=12, font_weight='bold')
        
        edge_labels = {(u, v): f"w:{d['weight']}" for u, v, d in G.edges(data=True)}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)
        
        plt.title("Граф зависимостей проекта")
        plt.axis('off')
        plt.tight_layout()
        plt.show()


class DependencyAnalyzer:
    def __init__(self, graph: DependencyGraph):
        self.graph = graph
        self.dfs_cache = {} 
    
    def find_dependencies_bfs(self, start: str) -> List[List[str]]:
        """Находит зависимости с помощью BFS, группируя по уровням"""
        if start not in self.graph.graph:
            return []
        
        visited = set()
        result = []
        queue = collections.deque([start])
        visited.add(start)
        
        while queue:
            level_size = len(queue)
            current_level = []
            
            for _ in range(level_size):
                node = queue.popleft()
                
                for neighbor in self.graph.graph.get(node, []):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        current_level.append(neighbor)
                        queue.append(neighbor)
            
            if current_level:
                result.append(current_level)
        
        return result
    
    def find_dependencies_dfs(self, start: str) -> Set[str]:
        """Находит все зависимости с помощью DFS (с кэшированием)"""
        if start in self.dfs_cache:
            return self.dfs_cache[start]
        
        def dfs(node: str, visited: Set[str]):
            if node in visited:
                return
            
            visited.add(node)
            for neighbor in self.graph.graph.get(node, []):
                dfs(neighbor, visited)
        
        visited = set()
        for neighbor in self.graph.graph.get(start, []):
            dfs(neighbor, visited)
        
        self.dfs_cache[start] = visited
        return visited
    
    def analyze_component(self, component: str):
        """Полный анализ компонента"""
        print(f"\n=== Анализ компонента '{component}' ===")
        
        bfs_result = self.find_dependencies_bfs(component)
        print("BFS анализ (по уровням):")
        for i, level in enumerate(bfs_result, 1):
            print(f"  Уровень {i}: {level}")
        
        dfs_result = self.find_dependencies_dfs(component)
        print(f"DFS анализ (все зависимости): {sorted(dfs_result)}")


def parse_dependencies(file_content: str) -> DependencyGraph:
    """Парсит зависимости из текстового файла"""
    graph = DependencyGraph()
    
    for line in file_content.strip().split('\n'):
        if 'зависит от' in line:
            parts = line.split('зависит от')
            component = parts[0].strip()
            dependencies = [dep.strip() for dep in parts[1].split(',')]
            
            graph.add_component(component)
            for dep in dependencies:
                if dep:  
                    graph.add_dependency(component, dep)
    
    return graph


def main():
    input_data = """
A зависит от B, C
B зависит от D
C зависит от D, E
E зависит от B
"""
    
    print("=== Анализ зависимостей в проекте ===\n")
    
    graph = parse_dependencies(input_data)
    analyzer = DependencyAnalyzer(graph)
    
    print("1. Проверка ацикличности и топологическая сортировка:")
    try:
        topo_order = graph.get_topological_order()
        print(f"   Граф ацикличный")
        print(f"   Топологический порядок: {topo_order}")
    except ValueError as e:
        print(f"   Ошибка: {e}")
    
    print("\n2. Критический путь:")
    try:
        critical_path = graph.get_critical_path()
        print(f"   Критический путь: {' -> '.join(critical_path)}")
        total_weight = sum(graph.weights.get((critical_path[i], critical_path[i+1]), 1) 
                          for i in range(len(critical_path)-1))
        print(f"   Общий вес критического пути: {total_weight}")
    except ValueError as e:
        print(f"   Ошибка: {e}")
    
    components_to_analyze = ['A', 'B', 'C', 'D', 'E']
    for component in components_to_analyze:
        if component in graph.graph:
            analyzer.analyze_component(component)
    
    print("\n3. Визуализация графа:")
    print("   Генерируем визуализацию...")

    graph.visualize_with_networkx()

    graph.visualize_with_graphviz("project_dependencies")

if __name__ == "__main__":
    main()