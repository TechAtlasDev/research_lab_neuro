import pyhoox
import random
from lib.brain import Brain
from rich.console import Console
from rich.progress import track

console = Console()

stats = {
    "synapses_formed": 0,
    "synapses_pruned": 0,
    "total_spikes": 0,
    "ltp_events": 0,
    "ltd_events": 0
}

@pyhoox.hook("brain_tick")
def natural_laws_protocol(brain, tick):
    # 1. Pruning (Decaimiento sináptico y Atrofia)
    # Ley natural: El cerebro ahorra energía. Las sinapsis que no se usan mueren.
    edges_to_remove = []
    for (u, v), w in list(brain.edges.items()):
        # Decaimiento metabólico pasivo constante
        new_w = w - 0.0005 
        if new_w <= 0.001:
            edges_to_remove.append((u, v))
        else:
            brain.edges[(u, v)] = new_w
            
    # Limpiar aristas muertas
    for u, v in edges_to_remove:
        if (u, v) in brain.edges:
            del brain.edges[(u, v)]
            del brain.edges[(v, u)]
            brain.adjacency[u].remove(v)
            brain.adjacency[v].remove(u)
            stats["synapses_pruned"] += 1
            
    # 2. Sinaptogénesis guiada por actividad (Simulación de BDNF)
    # En la naturaleza, las neuronas inactivas no generan axones. 
    # Solo segregan factores de crecimiento si están excitadas.
    active_neurons = [n for n in brain.nodes.values() if (tick - n.last_spike_tick) < 10]
    
    if len(active_neurons) >= 2:
        # Crecimiento enfocado en áreas de alta actividad
        for _ in range(10): # Múltiples intentos porque hay mucha energía
            n1, n2 = random.sample(active_neurons, 2)
            if not brain.has_edge(n1.id, n2.id):
                pos1 = n1.embedding["position"]
                pos2 = n2.embedding["position"]
                dist = sum((a - b) ** 2 for a, b in zip(pos1, pos2)) ** 0.5
                
                # La afinidad espacial importa, pero la actividad lo impulsa
                if random.random() < (1.0 - dist): 
                    weight = random.uniform(0.01, 0.05)
                    brain.add_edge(n1.id, n2.id, weight)
                    stats["synapses_formed"] += 1

@pyhoox.hook("neuron_spike")
def stdp_and_homeostasis(brain, neuron, tick):
    stats["total_spikes"] += 1
    
    # 3. Homeostasis (Plasticidad Intrínseca)
    # Si una neurona dispara, se vuelve ligeramente menos sensible para evitar la epilepsia
    neuron.embedding["threshold"] += 0.02
    
    for neighbor_id in brain.adjacency[neuron.id]:
        neighbor = brain.nodes[neighbor_id]
        time_diff = tick - neighbor.last_spike_tick
        
        # 4. Regla de Hebb Bidireccional (STDP completo)
        if 0 < time_diff <= 5:
            # LTP (Long-Term Potentiation): Dispararon juntas, reforzamos mucho.
            brain.update_weight(neuron.id, neighbor.id, 0.05)
            stats["ltp_events"] += 1
        else:
            # LTD (Long-Term Depression): Ruido asíncrono, castigamos la conexión.
            brain.update_weight(neuron.id, neighbor.id, -0.01)
            stats["ltd_events"] += 1

@pyhoox.hook("brain_tick")
def homeostasis_recovery(brain, tick):
    # El umbral base de la neurona se recupera lentamente durante el descanso
    for neuron in brain.nodes.values():
        if neuron.embedding["threshold"] > 0.5:
            neuron.embedding["threshold"] -= 0.001

def main():
    console.print("[bold magenta]Cerebro Orgánico: Poda, Factores de Crecimiento y Ritmo Circadiano[/bold magenta]\n")
    
    brain = Brain()
    NUM_NEURONS = 1000
    TOTAL_TICKS = 500
    
    for i in range(NUM_NEURONS):
        brain.add_neuron(f"N{i}")
        
    # Organos sensoriales conectados al mundo exterior
    sensory_neurons = [f"N{i}" for i in range(50)]
    
    console.print(f"[yellow]Simulando un organismo viviendo {TOTAL_TICKS} ciclos...[/yellow]")
    
    for t in track(range(TOTAL_TICKS), description="Viviendo..."):
        # 5. Ritmo Circadiano
        # El cuerpo tiene fases de actividad (Día) y descanso (Noche)
        es_dia = (t // 100) % 2 == 0  # 100 ciclos de día, 100 de noche
        
        if es_dia:
            # En el día, los sensores reciben ruido ambiental constante
            for sensor in sensory_neurons:
                if random.random() < 0.15: 
                    brain.nodes[sensor].inject(1.0)
                    
        brain.tick()
        
    console.print(f"\n[bold green]Etapa de vida completada.[/bold green]")
    console.print(f"Población neuronal: {len(brain.nodes)}")
    console.print(f"Sinapsis nacidas (BDNF): [green]{stats['synapses_formed']}[/green]")
    console.print(f"Sinapsis podadas (Atrofia): [red]{stats['synapses_pruned']}[/red]")
    console.print(f"Sinapsis vivas actuales: [cyan]{len(brain.edges)//2}[/cyan]")
    console.print(f"Energía consumida (Spikes): {stats['total_spikes']}")
    console.print(f"LTP (Consolidación de Memoria): {stats['ltp_events']}")
    console.print(f"LTD (Olvido Activo): {stats['ltd_events']}")

if __name__ == "__main__":
    main()
