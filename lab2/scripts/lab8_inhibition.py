import pyhoox
import random
from lib.brain import Brain
from rich.console import Console
from rich.progress import track

console = Console()

def monitor_activity(brain, tick, stats):
    """Cuenta el número de disparos por tick."""
    spikes = len([n for n in brain.nodes.values() if n.last_spike_tick == tick])
    stats["total_spikes"] += spikes
    if spikes > stats["max_spikes_per_tick"]:
        stats["max_spikes_per_tick"] = spikes

def run_experiment(name, has_inhibition):
    console.print(f"\n[bold magenta]--- Experimento: {name} ---[/bold magenta]")
    brain = Brain()
    brain.enable_standard_laws()
    
    # Desactivamos STDP y BDNF para que la estructura sea estática y ver solo la propagación
    # pyhoox.remove("brain_tick", bdnf_growth_law) # Podríamos quitarlos si tuviéramos acceso fácil a la fn original
    
    # 1. Crear neuronas
    for i in range(500):
        brain.add_neuron(f"N{i}")
        # Forzar inhibición si es necesario
        if not has_inhibition:
            brain.nodes[f"N{i}"].embedding["type"] = "excitatory"
        
    # 2. Cableado aleatorio y denso (propenso a epilepsia)
    all_nodes = list(brain.nodes.values())
    for n in all_nodes:
        # Cada neurona se conecta a 10 vecinas
        targets = random.sample(all_nodes, 10)
        for t in targets:
            if n.id != t.id:
                # Si la neurona es inhibitoria (GABA), en biología sus conexiones 
                # suelen tener un efecto de "veto" mucho más fuerte.
                multiplier = 2.0 if n.embedding["type"] == "inhibitory" else 1.0
                brain.add_edge(n.id, t.id, 0.15 * multiplier)
                
    stats = {"total_spikes": 0, "max_spikes_per_tick": 0}
    
    # Hook para monitorizar
    @pyhoox.hook("brain_tick")
    def logger(brain, tick):
        monitor_activity(brain, tick, stats)
        
    # 3. Simular un "Chispazo" Inicial (Inyectar mucha energía a 10 neuronas)
    for i in range(10):
        brain.nodes[f"N{i}"].inject(5.0)
        
    for t in track(range(200), description=f"Simulando {name}..."):
        brain.tick()
        
    pyhoox.remove("brain_tick", logger)
    
    console.print(f"Disparos Totales: [yellow]{stats['total_spikes']}[/yellow]")
    console.print(f"Pico de disparos simultáneos: [red]{stats['max_spikes_per_tick']}[/red] (Máximo posible: 500)")
    
    if stats['max_spikes_per_tick'] > 400:
        console.print("[bold red]⚠️ ¡EPILEPSIA DIGITAL DETECTADA! (Feedback Infinito)[/bold red]")
    else:
        console.print("[bold green]✅ CEREBRO SANO (Balance E/I Correcto)[/bold green]")

def main():
    console.print("[bold yellow]Laboratorio 8: Inhibición GABAérgica y Balance E/I[/bold yellow]")
    
    # Experimento A: Cerebro 100% Excitatorio
    run_experiment("Cerebro Sin Inhibición (100% Glutamato)", has_inhibition=False)
    
    # Experimento B: Cerebro Biológico (80% Excitatorio, 20% Inhibitorio)
    run_experiment("Cerebro Biológico (80% Glutamato, 20% GABA)", has_inhibition=True)

if __name__ == "__main__":
    main()
