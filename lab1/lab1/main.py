from engine import GraphEngine

class Graph:
    def __init__(self, dims: int=1):
        self.dims:int = dims;
        self.graph = {}
        self.edges = []
    
    def add_node(self, name:str, data:list[int]) -> bool:
        if name in list(self.graph.keys()):
            print (f"El nombre {name} ya fue establecido")
            return False

        if len(data) != self.dims:
            print (f"La data no tiene las dimensiones esperadas.")
            return False
        
        self.graph[name] = data
        return True

    def get_node(self, name:str) -> list[int]:
        data = self.graph.get(name, False)
        if data:
            return data
        print (f"No se encontró el nodo {name}.")

    def get_nodes(self) -> list[str]:
        return self.graph.keys()

    def add_edge(self, name_1:str, name_2:str, weight:float) -> bool:
        list_graph = list(self.graph.keys())
        if name_1 in list_graph and name_2 in list_graph:
            self.edges.append((name_1, name_2, weight))
            return True

        print (f"Uno o los dos nodos: {name_1}, {name_2} no fueron encontrados")
        return False

import random

grafo = Graph(2)

for i in range(random.randint(0, 100)):
    name = "".join(random.sample(list("abcdefghijklmnopqrstuvwxzy"), 10))
    data = [random.randint(0, 5), random.randint(0, 5)]

    grafo.add_node(
        name=name,
        data=data
    )

for i in range(random.randint(0, 40)):
    node_1 = random.choice(list(grafo.get_nodes()))
    node_2 = random.choice(list(grafo.get_nodes()))
    value = random.randint(0, 10)
        
    grafo.add_edge(node_1, node_2, value)

if __name__ == "__main__":
    engine = GraphEngine()
    engine.render(grafo)
