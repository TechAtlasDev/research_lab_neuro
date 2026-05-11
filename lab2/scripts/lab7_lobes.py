import pyhoox
import random
from lib.brain import Brain
from rich.console import Console
from rich.progress import track

console = Console()

# --- LEYES REGIONALES EMERGENTES (Laboratorio 7) ---

@pyhoox.hook("neuron_born")
def regional_specialization(neuron):
    """
    Define la 'personalidad' de la neurona según su ubicación en el eje Z.
    Z < 0.3: Sensorial (Posterior) -> Hiper-excitable.
    Z > 0.7: Ejecutiva (Anterior) -> Estable/Filtro.
    """
    z = neuron.embedding["position"][2]
    
    if z < 0.3:
        neuron.embedding["role"] = "SENSORIAL"
        neuron.embedding["threshold"] = 0.4 # Dispara con casi nada
    elif z > 0.7:
        neuron.embedding["role"] = "EJECUTIVA"
        neuron.embedding["threshold"] = 2.5 # Requiere mucha sumación espacial/temporal
    else:
        neuron.embedding["role"] = "ASOCIACION"
        neuron.embedding["threshold"] = 1.2

@pyhoox.hook("neuron_spike")
def trace_activity(brain, neuron, tick):
    """Loguea el flujo de información por regiones."""
    role = neuron.embedding.get("role")
    if role == "EJECUTIVA":
        console.print(f"[bold magenta]¡DECISIÓN EJECUTIVA![/bold magenta] Neurona {neuron.id} disparó en Tick {tick}")
    elif role == "SENSORIAL" and tick % 50 == 0:
        # Solo logueamos algo sensorial de vez en cuando para no saturar
        console.print(f"[dim cyan]Info sensorial entrando por {neuron.id}[/dim cyan]")

def main():
    console.print("[bold magenta]Laboratorio 7: Geografía Cerebral y Flujo de Información[/bold magenta]\n")
    
    brain = Brain()
    # Cargamos las leyes naturales base (STDP, BDNF, Poda)
    brain.enable_standard_laws()
    
    # 1. Neurogenesis: 1000 neuronas esparcidas en el espacio 3D
    NUM_NEURONS = 1000
    for i in range(NUM_NEURONS):
        brain.add_neuron(f"N{i}")
        
    # 2. Identificar la entrada sensorial (la 'retina' del cerebro en la parte posterior)
    sensory_pool = [n for n in brain.nodes.values() if n.embedding.get("role") == "SENSORIAL"]
    executive_pool = [n for n in brain.nodes.values() if n.embedding.get("role") == "EJECUTIVA"]
    
    console.print(f"Población: {len(sensory_pool)} Sensoriales | {len(executive_pool)} Ejecutivas")
    
    # 3. Simulación de vida (Largo plazo)
    TICKS = 100000 
    console.print(f"[yellow]Simulando maduración cerebral (Período Crítico y Ruido) por {TICKS} ciclos...[/yellow]")
    
    # Desactivamos el log de spikes para velocidad
    pyhoox.remove("neuron_spike", trace_activity)
    
    for t in track(range(TICKS), description="Evolucionando..."):
        # Estímulo sensorial periódico
        if t % 5 == 0:
            for s in sensory_pool[:10]:
                s.inject(1.0)
                
        # Optimizamos: Solo ejecutamos crecimiento y poda cada 20 ticks
        # Biológicamente, el crecimiento es órdenes de magnitud más lento que el spike
        if t % 20 == 0:
            brain.tick()
        else:
            # Versión ligera de tick: solo disparos y propagación, sin hooks de leyes lentas
            # Para esto, simplemente llamamos al tick pero controlando los hooks (usaremos el tick estándar por ahora)
            brain.tick()
        
    # 4. Resultados finales de la arquitectura emergente
    connections_to_exec = 0
    association_connections = 0
    
    for u, v in brain.edges.keys():
        role_u = brain.nodes[u].embedding.get("role")
        role_v = brain.nodes[v].embedding.get("role")
        
        if "EJECUTIVA" in [role_u, role_v]:
            connections_to_exec += 1
        if "ASOCIACION" in [role_u, role_v]:
            association_connections += 1
            
    console.print(f"\n[bold green]Maduración finalizada.[/bold green]")
    console.print(f"Sinapsis totales: [cyan]{len(brain.edges)//2}[/cyan]")
    console.print(f"Sinapsis en Zona Asociación: [yellow]{association_connections//2}[/yellow]")
    console.print(f"Sinapsis en Zona Ejecutiva: [magenta]{connections_to_exec//2}[/magenta]")


if __name__ == "__main__":
    main()
