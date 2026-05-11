import pyhoox
import random
from lib.brain import Brain
from rich.console import Console
from rich.progress import track

console = Console()

@pyhoox.hook("neuron_spike")
def motor_logger(brain, neuron, tick):
    # Hook personalizado para loguear solo actividad motora
    if neuron.id.startswith("MOTOR_"):
        console.print(f"[bold yellow]Movimiento:[/bold yellow] {neuron.id} en Tick {tick}")

def main():
    console.print("[bold magenta]Laboratorio 6: Arquitectura Modular y Reutilizable[/bold magenta]\n")
    
    # 1. Crear el cerebro
    brain = Brain()
    
    # 2. CARGAR LEYES PRECONSTRUIDAS (Todo lo anterior en una línea)
    brain.enable_standard_laws()
    
    # 3. Setup de Neuronas
    for i in range(100): brain.add_neuron(f"N{i}")
    
    # Órganos
    sensors = ["SENSOR_UP", "SENSOR_DOWN"]
    motors = ["MOTOR_UP", "MOTOR_DOWN"]
    for s in sensors: brain.add_neuron(s)
    for m in motors: brain.add_neuron(m)
    
    # 4. Inyectar instinto
    for i in range(2): brain.add_edge(sensors[i], motors[i], 0.05)
    
    console.print("[yellow]Simulando con leyes automáticas...[/yellow]")
    
    for t in track(range(500), description="Viviendo..."):
        # Estimulación sensorial simple
        if t % 10 == 0:
            brain.nodes["SENSOR_UP"].inject(1.0)
            
        brain.tick()

if __name__ == "__main__":
    main()
