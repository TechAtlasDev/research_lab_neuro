import random
import pyhoox
from lib.graph import Graph

class Neuron:
    def __init__(self, neuron_id: str):
        self.id = neuron_id
        self.embedding = {
            # 80% Excitatorio (Glutamato), 20% Inhibitorio (GABA)
            "type": random.choices(["excitatory", "inhibitory"], weights=[0.8, 0.2])[0],
            "threshold": random.uniform(0.5, 1.5),
            "energy": 1.0,
            "position": (random.random(), random.random(), random.random()) 
        }
        self.activation = 0.0
        self.last_spike_tick = -100 # Para STDP (historial de disparos)

    def inject(self, amount: float):
        self.activation += amount

    def check_spike(self, current_tick: int) -> bool:
        if self.activation >= self.embedding["threshold"]:
            self.last_spike_tick = current_tick
            self.activation = 0.0 # Refractario
            return True
        return False

    def __repr__(self):
        return f"Neuron({self.id}, type={self.embedding['type']})"

class Brain(Graph):
    def __init__(self):
        super().__init__()
        self.tick_count = 0
        self.dopamine_level = 0.0

    def enable_standard_laws(self):
        """Activa automáticamente todas las leyes biológicas (Poda, STDP, BDNF)."""
        from lib.laws import register_default_laws
        register_default_laws()

    def add_neuron(self, neuron_id: str):
        neuron = Neuron(neuron_id)
        # Añadimos el nodo pasándole el objeto Neuron como valor
        super().add_node(neuron_id, value=neuron)
        # Disparamos evento específico del cerebro
        pyhoox.trigger("neuron_born", neuron=neuron)

    def tick(self):
        """Avanza el tiempo biológico un ciclo."""
        self.tick_count += 1
        
        # 1. Comprobar quién dispara en este tick
        spiking_neurons = []
        for n_id, neuron in self.nodes.items():
            if neuron.check_spike(self.tick_count):
                spiking_neurons.append(neuron)
                
        # 2. Propagar energía por los axones (aristas)
        for neuron in spiking_neurons:
            pyhoox.trigger("neuron_spike", brain=self, neuron=neuron, tick=self.tick_count)
            # Propagar a vecinos
            energy_packet = neuron.embedding["energy"]
            if neuron.embedding["type"] == "inhibitory":
                energy_packet = -energy_packet
                
            for neighbor_id in self.adjacency[neuron.id]:
                weight = self.edges[(neuron.id, neighbor_id)]
                # La energía recibida depende del peso sináptico
                self.nodes[neighbor_id].inject(energy_packet * weight)
                
        # 3. Disparar el pulso general para crecimiento/poda
        pyhoox.trigger("brain_tick", brain=self, tick=self.tick_count)
