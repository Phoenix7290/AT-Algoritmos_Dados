from collections import deque
from typing import Dict, List


rede_microsservicos: Dict[str, List[str]] = {
    "Auth": ["Gateway", "Billing"],
    "Gateway": ["Frontend", "MobileApp"],
    "Billing": ["Notification", "Analytics"],
    "Frontend": ["CacheUI"],
    "Notification": ["Logger"],
    "Analytics": [],
    "CacheUI": [],
    "Logger": [],
}


def mapear_raio_falha_bfs(grafo: Dict[str, List[str]], no_inicial: str) -> List[str]:
    if no_inicial not in grafo:
        return []

    visitados = {no_inicial}
    ordem = [no_inicial]
    fila = deque([no_inicial])

    while fila:
        atual = fila.popleft()
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                visitados.add(vizinho)
                ordem.append(vizinho)
                fila.append(vizinho)

    return ordem


def mapear_raio_falha_bfs_por_distancia(grafo: Dict[str, List[str]], no_inicial: str) -> Dict[int, List[str]]:
    if no_inicial not in grafo:
        return {}

    distancia = {no_inicial: 0}
    fila = deque([no_inicial])
    grupos: Dict[int, List[str]] = {0: [no_inicial]}

    while fila:
        atual = fila.popleft()
        for vizinho in grafo.get(atual, []):
            if vizinho not in distancia:
                distancia[vizinho] = distancia[atual] + 1
                fila.append(vizinho)
                grupos.setdefault(distancia[vizinho], []).append(vizinho)

    return grupos


def encontrar_cadeia_profunda_dfs(grafo: Dict[str, List[str]], no_inicial: str) -> List[str]:
    if no_inicial not in grafo:
        return []

    caminho = [no_inicial]
    visitados = {no_inicial}
    atual = no_inicial

    while True:
        proximo = None
        for vizinho in grafo.get(atual, []):
            if vizinho not in visitados:
                proximo = vizinho
                break
        if proximo is None:
            break
        caminho.append(proximo)
        visitados.add(proximo)
        atual = proximo

    return caminho


if __name__ == "__main__":
    print("Ordem de mitigacao (BFS a partir de 'Auth')")
    ordem = mapear_raio_falha_bfs(rede_microsservicos, "Auth")
    print(ordem)

    print("\nAgrupado por raio de distancia")
    grupos = mapear_raio_falha_bfs_por_distancia(rede_microsservicos, "Auth")
    for distancia in sorted(grupos):
        print(f"  Distancia {distancia}: {grupos[distancia]}")

    print("\nCaminho critico de dependencia (DFS ate o 1o backtrack)")
    cadeia = encontrar_cadeia_profunda_dfs(rede_microsservicos, "Auth")
    print(" -> ".join(cadeia))
    print(f"Profundidade alcancada: {len(cadeia) - 1} saltos")

    print("\nOutros pontos de partida (para comparacao)")
    for origem in ["Gateway", "Billing", "MobileApp"]:
        print(f"  DFS a partir de '{origem}': {' -> '.join(encontrar_cadeia_profunda_dfs(rede_microsservicos, origem))}")