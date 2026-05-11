import pyhoox
from lib.graph import Graph
from rich.console import Console

console = Console()

# Registrar hooks para monitorear la construcción del grafo
@pyhoox.hook("node_added")
def on_node_added(key, value):
    console.print(f"[bold green]Hook:[/bold green] Nodo añadido -> [cyan]{key}[/cyan]")

@pyhoox.hook("edge_added")
def on_edge_added(u, v, w):
    console.print(f"[bold blue]Hook:[/bold blue] Arista creada -> [yellow]{u}[/yellow] --({w})-- [yellow]{v}[/yellow]")

def main():
    console.print("[bold magenta]Iniciando Laboratorio 1 con PyHoox[/bold magenta]\n")
    
    g = Graph()
    
    # Añadir nodos
    g.add_node("A")
    g.add_node("B")
    g.add_node("C")
    
    # Añadir aristas
    g.add_edge("A", "B", 5)
    g.add_edge("B", "C", 3)
    g.add_edge("A", "C", 10)
    
    console.print("\n[bold]Estado final del grafo:[/bold]")
    console.print(g)

if __name__ == "__main__":
    main()
