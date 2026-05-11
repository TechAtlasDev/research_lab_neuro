import random
import pyhoox

def pruning_law(brain, tick, decay=0.0005, min_weight=0.001):
    """
    HOOK: brain_tick
    Decaimiento metabólico pasivo. Elimina sinapsis que no se refuerzan.
    """
    edges_to_remove = []
    for (u, v), w in list(brain.edges.items()):
        new_w = w - decay
        if new_w <= min_weight:
            edges_to_remove.append((u, v))
        else:
            brain.edges[(u, v)] = new_w
            
    for u, v in edges_to_remove:
        if (u, v) in brain.edges:
            del brain.edges[(u, v)]
            del brain.edges[(v, u)]
            brain.adjacency[u].remove(v)
            brain.adjacency[v].remove(u)

def bdnf_growth_law(brain, tick, base_attempts=50, active_window=10):
    """
    HOOK: brain_tick
    Sinaptogénesis guiada por actividad con "Período Crítico".
    En la "infancia" del cerebro (ticks bajos), el crecimiento es explosivo.
    Con el tiempo, la plasticidad disminuye (maduración).
    """
    # Factor de envejecimiento: Disminuye la plasticidad con el tiempo
    age_factor = max(0.05, 1.0 / (1.0 + (tick / 50000.0)))
    current_attempts = int(base_attempts * age_factor)
    
    active_neurons = [n for n in brain.nodes.values() if (tick - n.last_spike_tick) < active_window]
    all_neurons = list(brain.nodes.values())
    
    if active_neurons and all_neurons and current_attempts > 0:
        for _ in range(current_attempts): 
            n1 = random.choice(active_neurons)
            n2 = random.choice(all_neurons)
            
            if n1.id != n2.id and not brain.has_edge(n1.id, n2.id):
                pos1 = n1.embedding["position"]
                pos2 = n2.embedding["position"]
                dist = sum((a - b) ** 2 for a, b in zip(pos1, pos2)) ** 0.5
                
                # Probabilidad basada en distancia
                if random.random() < (1.0 - dist): 
                    brain.add_edge(n1.id, n2.id, random.uniform(0.01, 0.05))


def stdp_law(brain, neuron, tick, ltp=0.05, ltd=-0.01, dopamine_factor=50.0):
    """
    HOOK: neuron_spike
    Plasticidad temporal. Las neuronas que disparan juntas se conectan.
    Soporta dopamina si el cerebro tiene el atributo 'dopamine_level'.
    """
    dopamine = getattr(brain, "dopamine_level", 0.0)
    multiplier = 1.0 + (dopamine * dopamine_factor)
    
    for neighbor_id in brain.adjacency[neuron.id]:
        neighbor = brain.nodes[neighbor_id]
        time_diff = tick - neighbor.last_spike_tick
        if 0 < time_diff <= 5:
            brain.update_weight(neuron.id, neighbor.id, ltp * multiplier)
        else:
            brain.update_weight(neuron.id, neighbor.id, ltd)

def homeostasis_law(brain, tick, recovery=0.001):
    """
    HOOK: brain_tick
    Recuperación de umbrales. Mantiene la estabilidad del sistema.
    """
    for neuron in brain.nodes.values():
        if neuron.embedding["threshold"] > 0.5:
            neuron.embedding["threshold"] -= recovery

def spontaneous_activity_law(brain, tick, noise_probability=0.01):
    """
    HOOK: brain_tick
    Ruido Termodinámico / Actividad Espontánea.
    En la biología, los canales iónicos se abren al azar. Esto asegura que el 
    cerebro nunca esté 100% en silencio, permitiendo el desarrollo in-utero.
    """
    # Para optimización, en lugar de iterar todas, tomamos una muestra aleatoria
    sample_size = int(len(brain.nodes) * noise_probability)
    if sample_size > 0:
        random_neurons = random.sample(list(brain.nodes.values()), sample_size)
        for neuron in random_neurons:
            # Una minúscula inyección de energía aleatoria
            neuron.inject(random.uniform(0.1, 0.3))

def register_default_laws():
    """
    Registra automáticamente el set de leyes biológicas estándar en pyhoox.
    """
    pyhoox.use("brain_tick", pruning_law)
    pyhoox.use("brain_tick", bdnf_growth_law)
    pyhoox.use("brain_tick", homeostasis_law)
    pyhoox.use("brain_tick", spontaneous_activity_law)
    pyhoox.use("neuron_spike", stdp_law)
