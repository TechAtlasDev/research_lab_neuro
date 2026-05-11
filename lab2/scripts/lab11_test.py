import matplotlib.pyplot as plt
import matplotlib.animation as animation
import networkx as nx
import random
import pyhoox
from lib.brain import Brain
from rich.console import Console

console = Console()

def run_visualization():
    # 1. Configuración del Cerebro
    brain = Brain()
    brain.enable_standard_laws()
    
    # Crear una estructura inicial: Pequeño mundo con algunas neuronas
    num_neurons = 30
    for i in range(num_neurons):
        brain.add_neuron(f"N{i}")
    
    # Conexiones iniciales aleatorias para tener algo que mostrar
    neuron_ids = list(brain.nodes.keys())
    for _ in range(25):
        u, v = random.sample(neuron_ids, 2)
        if not brain.has_edge(u, v):
            brain.add_edge(u, v, random.uniform(0.1, 0.3))

    # 2. Preparación de Matplotlib y NetworkX
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Crear un grafo temporal para inicializar las posiciones de los nodos
    G_init = nx.Graph()
    G_init.add_nodes_from(brain.nodes.keys())
    pos = nx.spring_layout(G_init) 

    # Variables para rastrear disparos recientes para la animación
    spiking_now = set()

    @pyhoox.hook("neuron_spike")
    def capture_spikes(brain, neuron, tick):
        spiking_now.add(neuron.id)

    def update(frame):
        nonlocal pos
        ax.clear()
        spiking_now.clear()
        
        # Estímulo sensorial aleatorio para mantener el cerebro "vivo"
        if frame % 5 == 0:
            target = random.choice(neuron_ids)
            brain.nodes[target].inject(1.0)
        
        # Avanzar el cerebro un tick
        brain.tick()
        
        # Crear objeto NetworkX desde el estado actual del cerebro
        G = nx.Graph()
        for n_id in brain.nodes:
            G.add_node(n_id)
        
        edges = []
        weights = []
        for (u, v), w in brain.edges.items():
            # Evitar duplicados para visualización (el grafo es no dirigido en lib/graph.py)
            if u < v:
                G.add_edge(u, v, weight=w)
                edges.append((u, v))
                weights.append(w * 5) # Escalar para visualización

        # Actualizar layout si el grafo cambia significativamente o mantener el anterior
        pos = nx.spring_layout(G, pos=pos, fixed=None, iterations=5)

        # Colores de los nodos: Rojo si disparó, Cyan si es excitatoria, Magenta si inhibitoria
        node_colors = []
        for n_id in G.nodes():
            if n_id in spiking_now:
                node_colors.append("red")
            else:
                n_type = brain.nodes[n_id].embedding["type"]
                node_colors.append("skyblue" if n_type == "excitatory" else "hotpink")

        # Dibujar aristas con grosores basados en el peso sináptico
        nx.draw_networkx_edges(G, pos, ax=ax, width=weights, edge_color="gray", alpha=0.5)
        
        # Dibujar nodos
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=500)
        
        # Etiquetas
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=8, font_family="sans-serif")

        ax.set_title(f"Brain Simulation - Tick: {brain.tick_count}\n(Red: Spike | Blue: Exc | Pink: Inh)", fontweight="bold")
        ax.axis("off")

    # Crear la animación
    ani = animation.FuncAnimation(fig, update, frames=200, interval=50, repeat=False)
    
    console.print("[bold green]Iniciando simulación animada...[/bold green]")
    console.print("[yellow]Cierra la ventana de la gráfica para terminar.[/yellow]")
    
    plt.show()

if __name__ == "__main__":
    run_visualization()
