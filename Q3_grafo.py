import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from Q3_rede_fibra import (
    arestas_mapa,
    construir_rede_grau_restrito,
    analisar_resiliencia,
)

coords = {
    "Coruna": (-8.40, 43.30),
    "Vigo": (-8.70, 42.20),
    "Oviedo": (-5.85, 43.36),
    "Bilbao": (-2.93, 43.26),
    "Valladolid": (-4.73, 41.65),
    "Zaragoza": (-0.88, 41.65),
    "Gerona": (2.82, 41.98),
    "Barcelona": (2.17, 41.39),
    "Madrid": (-3.70, 40.42),
    "Badajoz": (-6.97, 38.88),
    "Jaen": (-3.79, 37.77),
    "Albacete": (-1.86, 38.99),
    "Valencia": (-0.38, 39.47),
    "Murcia": (-1.13, 37.98),
    "Sevilla": (-5.99, 37.39),
    "Granada": (-3.60, 37.18),
    "Cadiz": (-6.30, 36.53),
}

arvore, grau, _ = construir_rede_grau_restrito(arestas_mapa)
_, com_backup, sem_backup, critica = analisar_resiliencia(arvore, arestas_mapa)

arestas_arvore_set = {frozenset((a, b)) for a, b, _ in arvore}

fig, ax = plt.subplots(figsize=(8, 10))

for a, b, w in arestas_mapa:
    xa, ya = coords[a]
    xb, yb = coords[b]
    ax.plot([xa, xb], [ya, yb], color="#cccccc", linewidth=1, zorder=1)

for a, b, w in arvore:
    xa, ya = coords[a]
    xb, yb = coords[b]
    ax.plot([xa, xb], [ya, yb], color="#2b6cb0", linewidth=2.5, zorder=2)

if critica is not None:
    cu, cv, cw = critica["aresta_principal"]
    xu, yu = coords[cu]
    xv, yv = coords[cv]
    ax.plot([xu, xv], [yu, yv], color="#e53e3e", linewidth=3.5, zorder=3,
            label=f"Aresta critica: {cu}-{cv} ({cw}km)")

    bu, bv, bw = critica["aresta_backup"]
    xbu, ybu = coords[bu]
    xbv, ybv = coords[bv]
    ax.plot([xbu, xbv], [ybu, ybv], color="#38a169", linewidth=2.5,
            linestyle="--", zorder=3, label=f"Backup sugerido: {bu}-{bv} ({bw}km)")

cidades_sem_backup = set()
for r in sem_backup:
    u, v, _ = r["aresta_principal"]
    cidades_sem_backup.add(u if grau[u] == 1 else v)

for cidade, (x, y) in coords.items():
    cor = "#dd6b20" if cidade in cidades_sem_backup else "#1a202c"
    ax.scatter([x], [y], s=80, color="white", edgecolor=cor, linewidth=2, zorder=4)
    ax.annotate(cidade, (x, y), textcoords="offset points", xytext=(6, 4), fontsize=9, color=cor)

ax.set_title("Rede de fibra otica - MST com restricao de grau\n"
              "(azul = rede principal | vermelho = aresta critica | verde tracejado = backup)",
              fontsize=11)
ax.set_xlabel("longitude (aprox.)")
ax.set_ylabel("latitude (aprox.)")
ax.legend(loc="lower left", fontsize=8)
ax.set_aspect("equal", adjustable="datalim")
fig.tight_layout()
fig.savefig("/home/ryansubu/software/algoritmos_avancados-AT/q3_visualizacao.png", dpi=150)
print("Imagem salva.")