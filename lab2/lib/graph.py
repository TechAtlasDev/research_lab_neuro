import pyhoox

class Graph:
    def __init__(self):
        self.nodes = {}
        self.adjacency = {}
        self.edges = {}

    def add_node(self, key: str, value=None):
        if key not in self.nodes:
            self.nodes[key] = value
            self.adjacency[key] = []
            pyhoox.trigger("node_added", key=key, value=value)
        else:
            print(f"Node '{key}' already exists")

    def add_edge(self, u, v, w):
        if u not in self.nodes or v not in self.nodes:
            print("Node does not exist")
        else:
            self.edges[(u, v)] = w
            self.edges[(v, u)] = w # undirected for now
            if v not in self.adjacency[u]:
                self.adjacency[u].append(v)
            if u not in self.adjacency[v]:
                self.adjacency[v].append(u)
            pyhoox.trigger("edge_added", u=u, v=v, w=w)

    def update_weight(self, u, v, delta):
        if (u, v) in self.edges:
            new_w = max(0.001, min(1.0, self.edges[(u, v)] + delta))
            self.edges[(u, v)] = new_w
            self.edges[(v, u)] = new_w

    def has_edge(self, u, v):
        return (u, v) in self.edges

    def __str__(self):
        return f"Graph(nodes={list(self.nodes.keys())}, edges={len(self.edges)//2})"