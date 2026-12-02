import os
import pandas as pd
import matplotlib.pyplot as plt

carpeta = os.path.dirname(os.path.abspath(__file__))

# cargar el archivo CSV (BehaviorSpace formato Table); valores finales a los 500 ticks
df = pd.read_csv(os.path.join(carpeta, 'boids.csv'), skiprows=6)

resumen = (
    df.groupby('peso_alineacion')
    .agg(
        pol_media=('polarizacion', 'mean'),
        pol_std=('polarizacion', 'std'),
        vec_media=('vecinos_promedio', 'mean'),
        vec_std=('vecinos_promedio', 'std'),
    )
    .round(3)
)

print('------Resultados------')
print('Boids: polarizacion y vecinos_promedio por peso_alineacion (30 replicas)')
print(resumen)

# Grafica 1: transicion orden-desorden
plt.figure(figsize=(7, 5))
plt.errorbar(resumen.index, resumen['pol_media'], yerr=resumen['pol_std'], fmt='o-', capsize=4)
plt.axhline(0.85, color='red', linestyle='--', label='polarizacion = 0.85')
plt.xlabel('peso_alineacion')
plt.ylabel('polarizacion promedio')
plt.title('Boids: transicion orden-desorden')
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica1_polarizacion.png'), dpi=150, bbox_inches='tight')

# Grafica 2: agrupamiento
plt.figure(figsize=(7, 5))
plt.errorbar(resumen.index, resumen['vec_media'], yerr=resumen['vec_std'], fmt='s-', color='darkgreen', capsize=4)
plt.xlabel('peso_alineacion')
plt.ylabel('vecinos_promedio')
plt.title('Boids: agrupamiento')
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica2_vecinos.png'), dpi=150, bbox_inches='tight')

# primer valor de peso_alineacion con polarizacion > 0.85
sobre = resumen[resumen['pol_media'] > 0.85]
if len(sobre) > 0:
    print(f'Primer peso_alineacion con polarizacion > 0.85: {sobre.index[0]}')
plt.show()

# ---------------- RESPUESTAS ----------------
# 1. Transicion de fase: la polarizacion crece de 0.09 (peso 0.0) a 0.47 (0.3) y 0.82 (0.6); supera 0.85
#    por primera vez con peso_alineacion = 1.0 (0.92) y satura en ~0.96-0.98 con 1.5-2.5. Por tanto la
#    bandada sincronizada (>0.85) aparece desde peso_alineacion ~ 1.0 (la transicion ocurre entre 0.6 y 1.0).
# 2. Con peso_cohesion = 3, peso_separacion = 3 y peso_alineacion = 0.0 la polarizacion queda en ~0.1
#    (vectores de velocidad que se cancelan: no hay direccion global) y vecinos_promedio es bajo (~7-8,
#    frente a ~20-30 cuando hay alineacion). Los agentes se atraen y se repelen sin coordinar el rumbo:
#    se forman grupos sueltos que se deshacen y se vuelven a formar (movimiento arremolinado/desordenado).
#    En las capturas de 300 ticks no se observo un remolino (milling) perfecto, solo ese agrupamiento
#    inestable; la firma en las metricas es: polarizacion ~0 con agrupamiento bajo-moderado.
