import pyhoox
import random
from lib.brain import Brain
from rich.console import Console

console = Console()

# --- LEYES NATURALES DEL CEREBRO ---
# Usamos pyhoox para inyectar estas leyes sin "ensuciar" la clase Brain

@pyhoox.hook("neuron_born")
def on_neuron_born(neuron):
    pos = tuple(round(p, 2) for p in neuron.embedding["position"])
    console.print(f"[bold cyan]Nacimiento:[/bold cyan] {neuron.id} ({neuron.embedding['type']}) en {pos}")

@pyhoox.hook("brain_tick")
def synaptogenesis_protocol(brain, tick):
    """
    Ley Biológica 1: Sinaptogénesis por proximidad.
    Simula el crecimiento de axones buscando conectarse.
    """
    neurons = list(brain.nodes.values())
    if len(neurons) < 2:
        return
        
    # Elegir dos neuronas aleatorias
    n1, n2 = random.sample(neurons, 2)
    
    if brain.has_edge(n1.id, n2.id):
        return # Ya están conectadas
        
    # Calcular distancia espacial euclidiana
    pos1 = n1.embedding["position"]
    pos2 = n2.embedding["position"]
    distance = sum((a - b) ** 2 for a, b in zip(pos1, pos2)) ** 0.5
    
    # La probabilidad de conexión es inversamente proporcional a la distancia
    chance = 1.0 - distance
    
    # Si están suficientemente cerca, se forma una sinapsis
    if random.random() < chance:
        # Pesos iniciales minúsculos y estocásticos
        weight = random.uniform(0.01, 0.1)
        brain.add_edge(n1.id, n2.id, weight)
        console.print(f"[bold green]Sinaptogénesis [Tick {tick}]:[/bold green] {n1.id} -> {n2.id} (Distancia: {distance:.2f}, Peso: {weight:.3f})")

@pyhoox.hook("neuron_spike")
def stdp_protocol(brain, neuron, tick):
    """
    Ley Biológica 2: Spike-Timing-Dependent Plasticity (STDP)
    Las neuronas que disparan juntas, se conectan más fuerte.
    """
    console.print(f"[bold red]SPIKE:[/bold red] {neuron.id} disparó en el tick {tick}!")
    
    # Evaluar vecinos para cambiar pesos
    for neighbor_id in brain.adjacency[neuron.id]:
        neighbor = brain.nodes[neighbor_id]
        
        # Si el vecino disparó recientemente (causalidad)
        time_diff = tick - neighbor.last_spike_tick
        
        if 0 < time_diff <= 3:
            # Fortalecer (Long-Term Potentiation - LTP)
            brain.update_weight(neuron.id, neighbor.id, 0.05)
            console.print(f"  [cyan]LTP (STDP):[/cyan] Conexión {neuron.id}-{neighbor.id} fortalecida (+0.05)")
        elif -3 <= time_diff < 0:
            # Debilitar (Long-Term Depression - LTD) - en este modelo simple el vecino disparó después, 
            # pero como estamos en el spike de 'neuron', time_diff siempre será positivo o 0 para los eventos pasados.
            # Solo manejaremos LTP para simplificar.
            pass

def main():
    console.print("[bold magenta]Iniciando Cerebro Dinámico (STDP y Activación)[/bold magenta]\n")
    
    brain = Brain()
    
    # 1. Neurogenesis
    for i in range(10):
        brain.add_neuron(f"N{i}")
        
    console.print("\n[bold yellow]Iniciando ciclos de tiempo...[/bold yellow]")
    
    for t in range(50):
        # Inyectar estímulo sensorial constante en N0 para ver actividad
        if t % 5 == 0:
            brain.nodes["N0"].inject(0.8) # Estímulo externo
            
        brain.tick()
        
    console.print(f"\n[bold]Estado final tras {brain.tick_count} ciclos biológicos:[/bold]")
    console.print(f"Total de sinapsis formadas: [green]{len(brain.edges)//2}[/green]")
    
    # Imprimir algunos pesos para ver aprendizaje
    if brain.edges:
        console.print("\n[bold]Muestra de conexiones (Pesos modificados por STDP):[/bold]")
        for (u, v), w in list(brain.edges.items())[:5]:
            console.print(f"  {u} -> {v}: {w:.3f}")

if __name__ == "__main__":
    main()
