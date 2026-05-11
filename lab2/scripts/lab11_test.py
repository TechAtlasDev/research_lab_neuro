import matplotlib.pyplot as plt
import matplotlib.animation as animation
import networkx as nx
import random
import pyhoox
from lib.brain import Brain
from rich.console import Console

console = Console()

def run_visualization():
    brain = Brain()
    brain.enable_standard_laws()

    num_neurons = 10
    for i in range(num_neurons):
        brain.add_neuron(f"N{i}")

    neuron_ids = list(brain.nodes.keys())
    for _ in range(25):
        u, v = random.sample(neuron_ids, 2)
        if not brain.has_edge(u, v):
            brain.add_edge(u, v, random.uniform(0.1, 0.3))

    fig, ax = plt.subplots(figsize=(10, 8))
    
    G_init = nx.Graph()
    G_init.add_nodes_from(brain.nodes.keys())
    pos = nx.spring_layout(G_init) 

    spiking_now = set()

    @pyhoox.hook("neuron_spike")
    def capture_spikes(brain, neuron, tick):
        spiking_now.add(neuron.id)

    def update(frame):
        nonlocal pos
        ax.clear()
        spiking_now.clear()

        if frame % 5 == 0:
            target = random.choice(neuron_ids)
            brain.nodes[target].inject(1.0)
        
        brain.tick()
        
        G = nx.Graph()

        for n_id in brain.nodes:
            G.add_node(n_id)

        edges = []
        weights = []
        for (u, v), w in brain.edges.items():
            if u < v:
                G.add_edge(u, v, weight=w)
                edges.append((u, v))
                weights.append(w * 5)
        pos = nx.spring_layout(G, pos=pos, fixed=None, iterations=5)

        node_colors = []
        for n_id in G.nodes():
            if n_id in spiking_now:
                node_colors.append("red")
            else:
                n_type = brain.nodes[n_id].embedding["type"]
                node_colors.append("skyblue" if n_type == "excitatory" else "hotpink")

        nx.draw_networkx_edges(G, pos, ax=ax, width=weights, edge_color="gray", alpha=0.5)
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=500)
        
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=8, font_family="sans-serif")

        ax.set_title(f"Brain Simulation - Tick: {brain.tick_count}\n(Red: Spike | Blue: Exc | Pink: Inh)", fontweight="bold")
        ax.axis("off")
    ani = animation.FuncAnimation(fig, update, frames=10000, interval=50, repeat=False)
    
    console.print("[bold green]Iniciando simulación animada...[/bold green]")
    console.print("[yellow]Cierra la ventana de la gráfica para terminar.[/yellow]")
    
    plt.show()

if __name__ == "__main__":
    run_visualization()
