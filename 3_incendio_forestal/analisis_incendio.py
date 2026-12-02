import os
import pandas as pd
import matplotlib.pyplot as plt

carpeta = os.path.dirname(os.path.abspath(__file__))

# cargar el archivo CSV (BehaviorSpace formato Table)
df = pd.read_csv(os.path.join(carpeta, 'incendio.csv'), skiprows=6)

resumen = (
    df.groupby('probabilidad_propagacion')
    .agg(quemado_medio=('pct_quemado', 'mean'), quemado_std=('pct_quemado', 'std'))
    .round(2)
)
print('------Resultados------')
print('Incendio: % del bosque quemado segun probabilidad_propagacion (30 replicas)')
print(resumen)

plt.figure(figsize=(7, 5))
plt.errorbar(resumen.index, resumen['quemado_medio'], yerr=resumen['quemado_std'], fmt='o-', capsize=4)
plt.axhline(90, color='gray', linestyle=':', label='90% del bosque')
plt.xlabel('probabilidad_propagacion (%)')
plt.ylabel('% del bosque quemado')
plt.title('Incendio forestal: transicion de percolacion')
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica_umbral.png'), dpi=150, bbox_inches='tight')
plt.show()

# ---------------- RESPUESTAS ----------------
# 1. Umbral critico: con 40-46% el fuego se apaga (<4% del bosque); entre 48% y 52% hay transicion
#    (12% -> 52% con gran dispersion entre replicas) y desde ~62% quema casi todo (>95%, dispersion minima).
#    El valor minimo para que el fuego atraviese casi todo el bosque es ~60-62%; el umbral de percolacion
#    (inicio de la transicion) esta en ~50-52%, cerca del valor teorico de 0.5 para este tipo de red.
# 2. Cortafuegos: son patches (grises) que nunca arden. Una fila completa que atraviese el bosque corta
#    el fuego por completo, sin importar la probabilidad; cortafuegos con huecos solo reducen el area
#    quemada y suben el umbral critico (hay que percolar por los huecos). El modelo incluye el switch
#    cortafuegos? (dos filas completas en y = +-20) para probarlo.
