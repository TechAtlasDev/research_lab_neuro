import pyhoox
import random
from lib.brain import Brain
from rich.console import Console
from rich.progress import track

console = Console()

# Estadísticas globales para no saturar la terminal
stats = {
    "synapses_formed": 0,
    "total_spikes": 0,
    "ltp_events": 0
}

@pyhoox.hook("brain_tick")
def synaptogenesis_protocol(brain, tick):
    neurons = list(brain.nodes.values())
    if len(neurons) < 2: return
        
    n1, n2 = random.sample(neurons, 2)
    if brain.has_edge(n1.id, n2.id): return
        
    pos1 = n1.embedding["position"]
    pos2 = n2.embedding["position"]
    distance = sum((a - b) ** 2 for a, b in zip(pos1, pos2)) ** 0.5
    
    # Probabilidad más estricta a gran escala para evitar grafos densos rápidamente
    chance = (1.0 - distance) * 0.1 
    
    if random.random() < chance:
        weight = random.uniform(0.001, 0.05)
        brain.add_edge(n1.id, n2.id, weight)
        stats["synapses_formed"] += 1

@pyhoox.hook("neuron_spike")
def stdp_protocol(brain, neuron, tick):
    stats["total_spikes"] += 1
    
    for neighbor_id in brain.adjacency[neuron.id]:
        neighbor = brain.nodes[neighbor_id]
        time_diff = tick - neighbor.last_spike_tick
        
        # STDP LTP Ventana de 5 ticks
        if 0 < time_diff <= 5:
            brain.update_weight(neuron.id, neighbor.id, 0.01)
            stats["ltp_events"] += 1

def main():
    console.print("[bold magenta]Iniciando Simulación a Gran Escala (1000 Neuronas)[/bold magenta]\n")
    
    brain = Brain()
    NUM_NEURONS = 1000
    TOTAL_TICKS = 200
    
    # 1. Neurogenesis Masiva
    console.print(f"[yellow]Generando {NUM_NEURONS} neuronas...[/yellow]")
    for i in range(NUM_NEURONS):
        brain.add_neuron(f"N{i}")
        
    # Definir Órganos
    sensory_neurons = [f"N{i}" for i in range(50)] # 50 neuronas sensoriales
    
    console.print(f"[yellow]Simulando {TOTAL_TICKS} ciclos de vida biológica...[/yellow]")
    
    # 2. Desarrollo con barra de progreso
    for t in track(range(TOTAL_TICKS), description="Ticking..."):
        # Estímulo sensorial ambiental aleatorio
        for sensor in sensory_neurons:
            if random.random() < 0.2: # 20% de probabilidad de recibir luz/sonido
                brain.nodes[sensor].inject(0.5)
                
        brain.tick()
        
    console.print(f"\n[bold green]Simulación Completada.[/bold green]")
    console.print(f"Neuronas totales: {len(brain.nodes)}")
    console.print(f"Sinapsis formadas (Crecimiento): {stats['synapses_formed']}")
    console.print(f"Total de Spikes (Actividad cerebral): {stats['total_spikes']}")
    console.print(f"Eventos de Aprendizaje (STDP-LTP): {stats['ltp_events']}")
    
    # Top neuronas más activas
    spikers = sorted([n for n in brain.nodes.values() if n.last_spike_tick > 0], 
                     key=lambda n: n.last_spike_tick, reverse=True)
    console.print(f"\nNeuronas que dispararon recientemente: {len(spikers)}")

if __name__ == "__main__":
    main()
