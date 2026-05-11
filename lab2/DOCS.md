# 🧠 Documentación de Hooks y Leyes (Graph Models Lab 2)

Este proyecto utiliza **pyhoox** para modularizar la lógica biológica del cerebro. A continuación se detallan los hooks disponibles y las leyes preconstruidas.

## 🎣 Hooks del Sistema

| Hook | Parámetros | Momento de ejecución |
| :--- | :--- | :--- |
| `node_added` | `key`, `value` | Cuando se añade un nodo/neurona al grafo. |
| `edge_added` | `u`, `v`, `w` | Cuando se crea una sinapsis física. |
| `neuron_born` | `neuron` | Específico de `Brain`, al nacer una neurona con embedding. |
| `neuron_spike` | `brain`, `neuron`, `tick` | Cuando una neurona supera su umbral y dispara. |
| `brain_tick` | `brain`, `tick` | En cada ciclo de tiempo biológico (pulso general). |

---

## 🏛️ Leyes Preconstruidas (`lib/laws.py`)

Puedes activar todas estas leyes llamando a `brain.enable_standard_laws()`.

### 1. `pruning_law` (Hook: `brain_tick`)
- **Descripción**: Simula la atrofia metabólica.
- **Acción**: Reduce el peso de todas las aristas en cada tick. Elimina la arista si cae por debajo del mínimo.

### 2. `bdnf_growth_law` (Hook: `brain_tick`)
- **Descripción**: Sinaptogénesis guiada por actividad.
- **Acción**: Neuronas que han disparado recientemente buscan otras neuronas activas para crear nuevas conexiones físicas basadas en proximidad.

### 3. `stdp_law` (Hook: `neuron_spike`)
- **Descripción**: Spike-Timing-Dependent Plasticity.
- **Acción**: Fortalece conexiones si hay causalidad temporal (LTP) y las debilita si hay ruido (LTD).
- **Modulador**: Si `brain.dopamine_level > 0`, el fortalecimiento es mucho mayor.

### 4. `homeostasis_law` (Hook: `brain_tick`)
- **Descripción**: Estabilidad del sistema.
- **Acción**: Recupera lentamente los umbrales de disparo y niveles de energía de las neuronas.

---

## 🚀 Cómo crear un "Mod"
Para añadir tu propia lógica natural, solo necesitas decorar una función con el hook correspondiente:

```python
import pyhoox

@pyhoox.hook("neuron_spike")
def mi_nueva_ley(brain, neuron, tick):
    print(f"La neurona {neuron.id} ha evolucionado!")
```
