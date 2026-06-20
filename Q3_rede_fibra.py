from typing import Dict, List, Tuple, Optional
from collections import deque

arestas_mapa: List[Tuple[str, str, int]] = [
    ("Coruna", "Vigo", 171),
    ("Coruna", "Valladolid", 455),
    ("Vigo", "Valladolid", 356),
    ("Oviedo", "Bilbao", 304),
    ("Valladolid", "Bilbao", 280),
    ("Valladolid", "Madrid", 193),
    ("Bilbao", "Madrid", 395),
    ("Bilbao", "Zaragoza", 324),
    ("Zaragoza", "Barcelona", 296),
    ("Barcelona", "Gerona", 100),
    ("Madrid", "Zaragoza", 325),
    ("Madrid", "Albacete", 251),
    ("Albacete", "Valencia", 191),
    ("Albacete", "Murcia", 150),
    ("Valencia", "Murcia", 241),
    ("Madrid", "Badajoz", 403),
    ("Madrid", "Jaen", 335),
    ("Jaen", "Granada", 66),
    ("Jaen", "Sevilla", 242),
    ("Granada", "Murcia", 278),
    ("Sevilla", "Cadiz", 125),
    ("Sevilla", "Granada", 256),
    ("Barcelona", "Valencia", 349),
]

GRAU_MAXIMO_PADRAO = 3
GRAU_MAXIMO_MADRID = 4


def limite_grau(cidade: str) -> int:
    return GRAU_MAXIMO_MADRID if cidade == "Madrid" else GRAU_MAXIMO_PADRAO


class UnionFind:
    def __init__(self, elementos):
        self._pai = {e: e for e in elementos}
        self._rank = {e: 0 for e in elementos}

    def find(self, x):
        raiz = x
        while self._pai[raiz] != raiz:
            raiz = self._pai[raiz]
        while self._pai[x] != raiz:
            self._pai[x], x = raiz, self._pai[x]
        return raiz

    def union(self, x, y) -> bool:
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self._rank[rx] < self._rank[ry]:
            rx, ry = ry, rx
        self._pai[ry] = rx
        if self._rank[rx] == self._rank[ry]:
            self._rank[rx] += 1
        return True


def construir_rede_grau_restrito(
    arestas: List[Tuple[str, str, int]]
) -> Tuple[List[Tuple[str, str, int]], Dict[str, int], bool]:
    cidades = sorted({a for a, b, w in arestas} | {b for a, b, w in arestas})
    dsu = UnionFind(cidades)
    grau = {c: 0 for c in cidades}

    arestas_ordenadas = sorted(arestas, key=lambda e: e[2])

    arvore: List[Tuple[str, str, int]] = []
    for a, b, w in arestas_ordenadas:
        if dsu.find(a) == dsu.find(b):
            continue
        if grau[a] >= limite_grau(a) or grau[b] >= limite_grau(b):
            continue
        dsu.union(a, b)
        grau[a] += 1
        grau[b] += 1
        arvore.append((a, b, w))

    conectado_totalmente = len({dsu.find(c) for c in cidades}) == 1
    return arvore, grau, conectado_totalmente


def _construir_adjacencia(arestas: List[Tuple[str, str, int]]) -> Dict[str, List[str]]:
    adj: Dict[str, List[str]] = {}
    for a, b, w in arestas:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    return adj


def _componente_alcancavel(adj: Dict[str, List[str]], origem: str) -> set:
    visitados = {origem}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for vizinho in adj.get(atual, []):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)
    return visitados


def analisar_resiliencia(
    arvore: List[Tuple[str, str, int]],
    arestas_originais: List[Tuple[str, str, int]],
):
    resultado_por_aresta = []

    for i, (u, v, w) in enumerate(arvore):
        arvore_sem_essa = arvore[:i] + arvore[i + 1:]
        adj_sem_essa = _construir_adjacencia(arvore_sem_essa)

        lado_u = _componente_alcancavel(adj_sem_essa, u)

        melhor_backup = None
        melhor_custo = None
        for a, b, peso in arestas_originais:
            if (a, b, peso) == (u, v, w) or (b, a, peso) == (u, v, w):
                continue
            cruza = (a in lado_u) != (b in lado_u)
            if cruza:
                if melhor_custo is None or peso < melhor_custo:
                    melhor_custo = peso
                    melhor_backup = (a, b, peso)

        if melhor_backup is None:
            impacto = float("inf")
        else:
            impacto = melhor_custo - w

        resultado_por_aresta.append(
            {
                "aresta_principal": (u, v, w),
                "aresta_backup": melhor_backup,
                "impacto": impacto,
            }
        )

    com_backup = [r for r in resultado_por_aresta if r["aresta_backup"] is not None]
    sem_backup = [r for r in resultado_por_aresta if r["aresta_backup"] is None]
    aresta_mais_critica = max(com_backup, key=lambda r: r["impacto"]) if com_backup else None
    return resultado_por_aresta, com_backup, sem_backup, aresta_mais_critica


def main():
    arvore, grau, conectado = construir_rede_grau_restrito(arestas_mapa)
    custo_total = sum(w for _, _, w in arvore)

    print("Segmentos de rede selecionados (arvore principal)")
    for a, b, w in sorted(arvore, key=lambda e: e[2]):
        print(f"  {a:12s} -- {b:12s}  {w:4d} km")
    print(f"\nNumero de cidades conectadas: {len(grau)}")
    print(f"Numero de segmentos: {len(arvore)} (esperado: {len(grau) - 1})")
    print(f"Rede totalmente conectada: {conectado}")
    print(f"Custo total minimo: {custo_total} km")

    print("\nGrau final por cidade (limite: 3, exceto Madrid: 4)")
    for cidade in sorted(grau):
        limite = limite_grau(cidade)
        status = "OK" if grau[cidade] <= limite else "VIOLOU O LIMITE"
        print(f"  {cidade:12s} grau={grau[cidade]}  (limite={limite})  {status}")

    resultado_por_aresta, com_backup, sem_backup, critica = analisar_resiliencia(arvore, arestas_mapa)

    if sem_backup:
        print("\nPontos unicos de falha (sem QUALQUER backup no mapa original)")
        for r in sem_backup:
            u, v, w = r["aresta_principal"]
            print(f"  {u:12s} -- {v:12s} ({w:4d} km)  -> nenhuma rota alternativa existe no mapa")
        print("  (Essas cidades possuem uma unica ligacao em TODO o grafo original,")
        print("   nao apenas na arvore. Resiliencia aqui exigiria uma nova fibra fisica,")
        print("   nao uma realocacao de aresta existente.)")

    print("\nAnalise de resiliencia: arestas com backup viavel (impacto por aresta)")
    for r in sorted(com_backup, key=lambda r: r["impacto"], reverse=True):
        u, v, w = r["aresta_principal"]
        bu, bv, bw = r["aresta_backup"]
        print(
            f"  {u:12s} -- {v:12s} ({w:4d} km)  -> backup: {bu} -- {bv} ({bw} km)"
            f"   impacto: +{r['impacto']} km"
        )

    if critica is not None:
        u, v, w = critica["aresta_principal"]
        bu, bv, bw = critica["aresta_backup"]
        novo_custo = custo_total - w + bw

        print("\nAresta mais critica da rede (entre as que possuem backup)")
        print(f"  Aresta critica: {u} -- {v} ({w} km)")
        print(f"  Aresta de backup recomendada: {bu} -- {bv} ({bw} km)")
        print(f"  Impacto (aumento de custo se falhar): +{critica['impacto']} km")
        print(f"  Custo total ajustado apos falha + backup: {novo_custo} km")


if __name__ == "__main__":
    main()
