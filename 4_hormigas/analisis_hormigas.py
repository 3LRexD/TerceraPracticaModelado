import os
import pandas as pd
import matplotlib.pyplot as plt

carpeta = os.path.dirname(os.path.abspath(__file__))

# cargar el archivo CSV (BehaviorSpace formato Table); cada corrida dura 1000 ticks
df = pd.read_csv(os.path.join(carpeta, 'hormigas.csv'), skiprows=6)

# porcentaje de viajes a la fuente B
df['pct_viajes_B'] = 100 - df['pct_viajes_A']

resumen = (
    df.groupby('tasa_evaporacion')
    .agg(
        comida_media=('comida_recolectada', 'mean'),
        comida_std=('comida_recolectada', 'std'),
        pctA_media=('pct_viajes_A', 'mean'),
        pctA_std=('pct_viajes_A', 'std'),
        pctB_media=('pct_viajes_B', 'mean'),
    )
    .round(2)
)

print('------Resultados------')
print('Hormigas: comida recolectada y % de viajes a la fuente A por tasa_evaporacion (30 replicas)')
print(resumen)

# Grafica 1: evaporacion vs comida recolectada (barras de error = desviacion estandar)
plt.figure(figsize=(7, 5))
plt.errorbar(resumen.index, resumen['comida_media'], yerr=resumen['comida_std'],
             fmt='o-', capsize=4)
plt.xlabel('tasa_evaporacion')
plt.ylabel('comida_recolectada promedio')
plt.title('Hormigas: comida recolectada segun la evaporacion')
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica1_comida.png'), dpi=150, bbox_inches='tight')

# Grafica 2: barras comparando % de explotacion de la fuente A (cercana) y B (lejana)
x = range(len(resumen))
ancho = 0.38
plt.figure(figsize=(8, 5))
plt.bar([i - ancho / 2 for i in x], resumen['pctA_media'], ancho, label='Fuente A (cercana)', color='tab:orange')
plt.bar([i + ancho / 2 for i in x], resumen['pctB_media'], ancho, label='Fuente B (lejana)', color='tab:blue')
plt.xticks(list(x), resumen.index)
plt.xlabel('tasa_evaporacion')
plt.ylabel('% de viajes')
plt.title('Hormigas: explotacion de cada fuente')
plt.legend()
plt.savefig(os.path.join(carpeta, 'grafica2_fuentes.png'), dpi=150, bbox_inches='tight')
plt.show()

# ---------------- RESPUESTAS ----------------
# 1. La recoleccion maxima ocurre con tasa_evaporacion ~0.05 (~540 de comida, 1000 ticks), seguida de 0.01
#    (~511). Valores muy bajos fallan porque la feromona casi no se evapora: los rastros viejos se
#    mantienen (y se saturan) aunque ya no sirvan, hay poca capacidad de corregir. Valores altos (0.35-0.50)
#    fallan porque el rastro desaparece antes de que otras hormigas lo sigan: se pierde la comunicacion
#    indirecta y las hormigas vuelven a la busqueda aleatoria (275 con 0.50). La comida cae de forma
#    monotona al subir la evaporacion desde 0.05.
# 2. Ninguna hormiga conoce las coordenadas. La fuente A esta mas cerca, por lo que sus viajes de ida y
#    vuelta son mas cortos: con el mismo tiempo se refuerza mas veces el rastro A (+15 por paso), y
#    ademas A se encuentra antes. Un rastro mas fuerte atrae a mas hormigas (retroalimentacion positiva)
#    mientras el rastro de B, largo y debil, se evapora. Resultado: ~63-70% de los viajes van a A.
#    La explotacion de B no llega a cero porque hay exploracion aleatoria y las fuentes son inagotables.
