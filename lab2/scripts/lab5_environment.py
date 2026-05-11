import pyhoox
import random
import math
from lib.brain import Brain
from rich.console import Console
from rich.progress import track

console = Console()

# --- EL MUNDO FÍSICO ---
environment = {
    "organism_pos": [0, 0],
    "food_pos": [5, 5],
    "dopamine_level": 0.0, # El neurotransmisor del aprendizaje
    "food_eaten": 0
}

stats = {
    "synapses_formed": 0,
    "synapses_pruned": 0,
    "total_spikes": 0,
    "ltp_events": 0,
    "ltd_events": 0,
    "moves": {"UP": 0, "DOWN": 0, "LEFT": 0, "RIGHT": 0}
}

@pyhoox.hook("brain_tick")
def natural_laws_protocol(brain, tick):
    # Pruning (Un poco menos agresivo para dar tiempo a aprender)
    edges_to_remove = []
    for (u, v), w in list(brain.edges.items()):
        new_w = w - 0.0001 
        if new_w <= 0.001:
            edges_to_remove.append((u, v))
        else:
            brain.edges[(u, v)] = new_w
            
    for u, v in edges_to_remove:
        if (u, v) in brain.edges:
            del brain.edges[(u, v)]
            del brain.edges[(v, u)]
            brain.adjacency[u].remove(v)
            brain.adjacency[v].remove(u)
            stats["synapses_pruned"] += 1
            
    # BDNF Sinaptogénesis
    active_neurons = [n for n in brain.nodes.values() if (tick - n.last_spike_tick) < 10]
    if len(active_neurons) >= 2:
        for _ in range(10): 
            n1, n2 = random.sample(active_neurons, 2)
            if not brain.has_edge(n1.id, n2.id):
                pos1 = n1.embedding["position"]
                pos2 = n2.embedding["position"]
                dist = sum((a - b) ** 2 for a, b in zip(pos1, pos2)) ** 0.5
                if random.random() < (1.0 - dist): 
                    weight = random.uniform(0.01, 0.05)
                    brain.add_edge(n1.id, n2.id, weight)
                    stats["synapses_formed"] += 1
                    
    # La dopamina se reabsorbe rápidamente en el cerebro (vida media corta)
    environment["dopamine_level"] *= 0.8

@pyhoox.hook("neuron_spike")
def stdp_and_neuromodulation(brain, neuron, tick):
    stats["total_spikes"] += 1
    neuron.embedding["threshold"] += 0.02 # Homeostasis
    
    # 🌟 NEUROMODULACIÓN REWARD-MODULATED STDP 🌟
    # Si hay dopamina en el cerebro, el LTP se vuelve exponencialmente más fuerte.
    # Así es como aprendemos qué acciones nos dieron una recompensa.
    dopamine_multiplier = 1.0 + (environment["dopamine_level"] * 50.0)
    
    for neighbor_id in brain.adjacency[neuron.id]:
        neighbor = brain.nodes[neighbor_id]
        time_diff = tick - neighbor.last_spike_tick
        
        if 0 < time_diff <= 5:
            # LTP potenciado por Dopamina
            brain.update_weight(neuron.id, neighbor.id, 0.02 * dopamine_multiplier)
            stats["ltp_events"] += 1
        else:
            # LTD normal (olvido de ruido)
            brain.update_weight(neuron.id, neighbor.id, -0.005)
            stats["ltd_events"] += 1

@pyhoox.hook("brain_tick")
def homeostasis_recovery(brain, tick):
    for neuron in brain.nodes.values():
        if neuron.embedding["threshold"] > 0.5:
            neuron.embedding["threshold"] -= 0.001

@pyhoox.hook("neuron_spike")
def motor_cortex(brain, neuron, tick):
    # CORTEZA MOTORA: Conecta el cerebro con el cuerpo
    if not neuron.id.startswith("MOTOR_"): return
    
    action = neuron.id.split("_")[1]
    stats["moves"][action] += 1
    
    # Mover el cuerpo físico
    if action == "UP": environment["organism_pos"][1] += 1
    elif action == "DOWN": environment["organism_pos"][1] -= 1
    elif action == "RIGHT": environment["organism_pos"][0] += 1
    elif action == "LEFT": environment["organism_pos"][0] -= 1
    
    # Evaluar si llegamos a la comida (RECOMPENSA BIOLÓGICA)
    ox, oy = environment["organism_pos"]
    fx, fy = environment["food_pos"]
    
    if ox == fx and oy == fy:
        environment["food_eaten"] += 1
        console.print(f"[bold red]¡COMIDA DEVORADA! (Recompensa {environment['food_eaten']} en Tick {tick})[/bold red]")
        # 🔥 LIBERACIÓN DE DOPAMINA AL COMER 🔥
        environment["dopamine_level"] = 1.0 
        
        # La comida reaparece en otro lado
        environment["food_pos"] = [random.randint(-5, 5), random.randint(-5, 5)]

def main():
    console.print("[bold magenta]Laboratorio 5: Entorno, Instintos y Dopamina[/bold magenta]\n")
    
    brain = Brain()
    NUM_NEURONS = 1000
    TOTAL_TICKS = 10000 # Más tiempo para que el organismo aprenda
    
    # 1. Crear neuronas de la corteza general
    for i in range(NUM_NEURONS - 8): 
        brain.add_neuron(f"N{i}")
        
    # 2. Órganos Sensoriales y Motores
    sensors = ["SENSOR_UP", "SENSOR_DOWN", "SENSOR_LEFT", "SENSOR_RIGHT"]
    motors = ["MOTOR_UP", "MOTOR_DOWN", "MOTOR_LEFT", "MOTOR_RIGHT"]
    
    for s in sensors: brain.add_neuron(s)
    for m in motors: brain.add_neuron(m)
        
    # 3. GENÉTICA (INSTINTOS BÁSICOS)
    # Ningún animal nace 100% en blanco. Tienen reflejos instintivos muy débiles.
    # Aquí pre-cableamos los sensores a los motores con un peso mínimo.
    for i in range(4):
        brain.add_edge(sensors[i], motors[i], 0.03) # Peso muy débil
        
    console.print(f"[yellow]El organismo explorará el entorno por {TOTAL_TICKS} ciclos...[/yellow]")
    
    for t in track(range(TOTAL_TICKS), description="Explorando..."):
        # VISIÓN: Inyectar energía en los sensores correspondientes a la posición de la comida
        ox, oy = environment["organism_pos"]
        fx, fy = environment["food_pos"]
        
        if fy > oy: brain.nodes["SENSOR_UP"].inject(1.0)
        elif fy < oy: brain.nodes["SENSOR_DOWN"].inject(1.0)
        
        if fx > ox: brain.nodes["SENSOR_RIGHT"].inject(1.0)
        elif fx < ox: brain.nodes["SENSOR_LEFT"].inject(1.0)
        
        # REFLEJOS INNATOS (Motor Babbling): Pequeños movimientos aleatorios 
        # necesarios para que un bebé aprenda a moverse y descubra recompensas
        if random.random() < 0.05:
            random_motor = random.choice(motors)
            brain.nodes[random_motor].inject(1.0)
                    
        brain.tick()
        
    console.print(f"\n[bold green]Etapa de vida completada.[/bold green]")
    console.print(f"Comida devorada (Recompensas): [bold yellow]{environment['food_eaten']}[/bold yellow]")
    console.print(f"Movimientos musculares ejecutados: {stats['moves']}")
    console.print(f"Sinapsis nacidas: {stats['synapses_formed']}")
    console.print(f"Eventos STDP (Aprendizaje modificado por Dopamina): {stats['ltp_events']}")

if __name__ == "__main__":
    main()
