import os
import pandas as pd
import matplotlib.pyplot as plt

carpeta = os.path.dirname(os.path.abspath(__file__))

# cargar el archivo CSV (BehaviorSpace formato Table)
df = pd.read_csv(os.path.join(carpeta, 'trafico.csv'), skiprows=6)

# Se usan los promedios de los ticks 101-300 (se descartan los 100 ticks de calentamiento)
# densidad = num_coches / 100 celdas
df['densidad'] = df['num_coches'] / 100

resumen = (
    df.groupby(['p_frenado', 'densidad'])
    .agg(
        vel_media=('velocidad_promedio_estable', 'mean'),
        vel_std=('velocidad_promedio_estable', 'std'),
        flujo_medio=('flujo_estable', 'mean'),
        flujo_std=('flujo_estable', 'std'),
    )
    .round(3)
)

print('------Resultados------')
print('Trafico NaSch: velocidad y flujo por p_frenado y densidad (30 replicas)')
print(resumen)

colores = {0.0: 'tab:blue', 0.3: 'tab:red'}
nombres = {0.0: 'p_frenado = 0.0 (ideales)', 0.3: 'p_frenado = 0.3 (reales)'}

# Grafica 1: densidad vs velocidad promedio
plt.figure(figsize=(7, 5))
for p, g in resumen.groupby(level='p_frenado'):
    g = g.droplevel('p_frenado')
    plt.errorbar(g.index, g['vel_media'], yerr=g['vel_std'], fmt='o-', capsize=3,
                 color=colores[p], label=nombres[p])
plt.xlabel('densidad (coches / celda)')
plt.ylabel('velocidad_promedio')
plt.title('Diagrama fundamental: velocidad')
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica1_velocidad.png'), dpi=150, bbox_inches='tight')

# Grafica 2: densidad vs flujo vehicular (con barras de error para ver la variabilidad)
plt.figure(figsize=(7, 5))
for p, g in resumen.groupby(level='p_frenado'):
    g = g.droplevel('p_frenado')
    plt.errorbar(g.index, g['flujo_medio'], yerr=g['flujo_std'], fmt='s-', capsize=3,
                 color=colores[p], label=nombres[p])
plt.xlabel('densidad (coches / celda)')
plt.ylabel('flujo_vehicular promedio')
plt.title('Diagrama fundamental: flujo')
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica2_flujo.png'), dpi=150, bbox_inches='tight')

# densidad de flujo maximo y variabilidad por escenario
for p, g in resumen.groupby(level='p_frenado'):
    g = g.droplevel('p_frenado')
    print(f'p_frenado={p}: flujo maximo {g["flujo_medio"].max():.3f} en densidad {g["flujo_medio"].idxmax():.1f}')
    print(f'p_frenado={p}: desviacion estandar promedio del flujo entre replicas {g["flujo_std"].mean():.4f}')

# Barrido fino (num_coches 5..40 de 1 en 1) para ubicar con precision el maximo del flujo
fino = pd.read_csv(os.path.join(carpeta, 'trafico_fino.csv'), skiprows=6)
fino['densidad'] = fino['num_coches'] / 100
fino_res = fino.groupby(['p_frenado', 'densidad'])['flujo_estable'].mean()
plt.figure(figsize=(7, 5))
for p, g in fino_res.groupby(level='p_frenado'):
    g = g.droplevel('p_frenado')
    plt.plot(g.index, g.values, 'o-', color=colores[p], label=nombres[p])
    print(f'Barrido fino, p_frenado={p}: flujo maximo {g.max():.3f} en densidad {g.idxmax():.2f}')
plt.xlabel('densidad (coches / celda)')
plt.ylabel('flujo_vehicular promedio')
plt.title('Flujo: barrido fino alrededor del maximo')
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta, 'grafica3_flujo_fino.png'), dpi=150, bbox_inches='tight')
plt.show()

# ---------------- RESPUESTAS ----------------
# 1. Capacidad critica: con p_frenado = 0.0 el flujo maximo es ~0.83 en densidad 0.17 (barrido fino;
#    en el barrido de pasos de 0.1 el maximo es 0.8 en 0.2), que coincide con la teoria v_max/(v_max+1) = 5/6
#    en densidad 1/6. Con p_frenado = 0.3 el maximo baja a ~0.53 en densidad ~0.12. Pasada esa densidad
#    el flujo cae porque aparecen atascos fantasma (ondas de frenado hacia atras).
# 2. Impacto humano: la aleatoriedad reduce la capacidad maxima de la via (0.83 -> 0.53, ~36% menos) y
#    desplaza el maximo a densidades menores (los atascos aparecen antes). Ademas introduce variabilidad
#    entre replicas: con p_frenado = 0.0 la desviacion estandar es 0 (sistema determinista, solo depende
#    de la configuracion inicial), con 0.3 es positiva y mayor cerca de la transicion (densidad 0.2-0.3).
