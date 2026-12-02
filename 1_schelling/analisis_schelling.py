import os
import pandas as pd
import matplotlib.pyplot as plt

# carpeta donde esta este script (para que funcione desde cualquier lugar)
carpeta = os.path.dirname(os.path.abspath(__file__))

# cargar el archivo CSV (BehaviorSpace formato Table: las primeras 6 lineas son metadatos)
df = pd.read_csv(os.path.join(carpeta, 'schelling.csv'), skiprows=6)

# cada corrida termina con %_felices == 100 o a los 500 ticks, asi que hay una fila por corrida
resumen = (
    df.groupby('umbral_similitud')
    .agg(
        similitud_media=('%_similitud_real', 'mean'),
        similitud_std=('%_similitud_real', 'std'),
        ticks_medio=('ticks', 'mean'),
        ticks_std=('ticks', 'std'),
        convergieron=('%_felices', lambda x: (x == 100).sum()),
        replicas=('[run number]', 'count'),
    )
    .round(2)
)

print('------Resultados------')
print('Schelling: media y desviacion estandar por umbral_similitud (30 replicas)')
print(resumen)

# Grafica 1: umbral vs similitud real con barras de error y la recta y = x
plt.figure(figsize=(7, 5))
plt.errorbar(resumen.index, resumen['similitud_media'], yerr=resumen['similitud_std'],
             fmt='o-', capsize=4, label='%_similitud_real promedio')
plt.plot([0, 100], [0, 100], 'r--', label='y = x (sin segregacion emergente)')
plt.xlabel('umbral_similitud (%)')
plt.ylabel('%_similitud_real promedio')
plt.title('Schelling: tolerancia individual vs. similitud real')
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica1_similitud.png'), dpi=150, bbox_inches='tight')

# Grafica 2: umbral vs ticks promedio de convergencia
plt.figure(figsize=(7, 5))
plt.errorbar(resumen.index, resumen['ticks_medio'], yerr=resumen['ticks_std'],
             fmt='s-', color='darkgreen', capsize=4)
plt.axhline(500, color='gray', linestyle=':', label='limite de 500 ticks')
plt.xlabel('umbral_similitud (%)')
plt.ylabel('ticks promedio de convergencia')
plt.title('Schelling: tiempo hasta que todos son felices')
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica2_ticks.png'), dpi=150, bbox_inches='tight')
plt.show()

# ---------------- RESPUESTAS ----------------
# 1. Con umbral del 30% la similitud real promedio es ~74% (+-1.7). Difiere tanto de la tolerancia
#    individual porque la regla es local pero el efecto es colectivo: cada vez que un agente infeliz se
#    muda, cambia el vecindario de otros (los que dejo y los que recibe) y se forman cumulos. El
#    sistema solo se detiene cuando todos estan conformes, y ese estado casi siempre es un mosaico de
#    zonas de un solo grupo. Aun agentes "tolerantes" (aceptan 70% de vecinos distintos) generan una
#    segregacion macroscopica fuerte. Como referencia, sin segregacion la similitud seria ~50%.
# 2. El sistema colapsa en umbral = 80%: ninguna de las 30 replicas converge en 500 ticks y solo ~13%
#    de los agentes esta feliz. Antes sube el costo: 11 ticks con 30%, 31 con 60% y 62 con 70%.
#    Con 80% es casi imposible que todos tengan vecinos asi de parecidos con solo 20% de celdas vacias.
