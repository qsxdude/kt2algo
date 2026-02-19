def test_cyclic_dependencies():
    """Тест с циклическими зависимостями"""
    print("Тест: Циклические зависимости")
    
    cyclic_data = """
A зависит от B
B зависит от C  
C зависит от A
"""
    
    graph = parse_dependencies(cyclic_data)
    
    try:
        order = graph.get_topological_order()
        print("Топологический порядок:", order)
    except ValueError as e:
        print("Обнаружен цикл:", e)

def test_complex_project():
    """Тест сложного проекта"""
    print("\n Тест: Сложный проект ")
    
    complex_data = """
UI зависит от BusinessLogic, WebFramework
BusinessLogic зависит от Database, AuthService
Database зависит от FileSystem
AuthService зависит от Database, CryptoLibrary
WebFramework зависит от NetworkLibrary
CryptoLibrary зависит от MathLibrary
"""
    
    graph = parse_dependencies(complex_data)
    analyzer = DependencyAnalyzer(graph)
    
    print("Топологический порядок:", graph.get_topological_order())
    print("Критический путь:", graph.get_critical_path())
    
    analyzer.analyze_component("UI")

def test_weighted_dependencies():
    """Тест с весами зависимостей"""
    print("\n Тест: Зависимости с весами ")
    
    graph = DependencyGraph()
    
    graph.add_dependency("A", "B", weight=5)
    graph.add_dependency("A", "C", weight=3)
    graph.add_dependency("B", "D", weight=10)
    graph.add_dependency("C", "D", weight=2)
    graph.add_dependency("C", "E", weight=8)
    graph.add_dependency("D", "F", weight=1)
    
    print("Топологический порядок:", graph.get_topological_order())
    print("Критический путь:", graph.get_critical_path())
    
    graph.visualize_with_networkx()

if __name__ == "__main__":
    test_cyclic_dependencies()
    test_complex_project() 
    test_weighted_dependencies()