import heapq
import math

GRAFO = {
    "Centro": [("Botafogo", 18), ("Tijuca", 16), ("Madureira", 34)],
    "Barra": [("Jacarepagua", 16), ("Ipanema", 32), ("Centro", 40)],
    "Botafogo": [("Copacabana", 10), ("Ipanema", 14), ("Centro", 20)],
    "Copacabana": [("Ipanema", 9), ("Botafogo", 12), ("Centro", 28)],
    "Ipanema": [("Copacabana", 10), ("Botafogo", 16), ("Barra", 30)],
    "Tijuca": [("Centro", 18), ("Madureira", 26), ("Botafogo", 22)],
    "Madureira": [("Tijuca", 30), ("Centro", 35), ("Jacarepagua", 28)],
    "Jacarepagua": [("Barra", 18), ("Madureira", 26)],
}

deliveries = [
    ("Copacabana", 10, 45, 4),
    ("Ipanema", 25, 75, 5),
    ("Tijuca", 15, 60, 3),
    ("Madureira", 60, 130, 3),
    ("Jacarepagua", 80, 150, 2),
    ("Botafogo", 20, 70, 2),
]

HUB_A = "Centro"
HUB_B = "Barra"
W_PRIORIDADE = 10
W_CUSTO = 1
W_PENALIDADE_ATRASO = 8
W_URGENCIA = 2
JANELA_REF_URGENCIA = 60
PRIORIDADE_MAX = 5


def mostrar_adjacencias(no):
    print(f"Vizinhos de '{no}':")
    for destino, peso in GRAFO.get(no, []):
        print(f"   {no} -> {destino} ({peso} min)")
    print()


def dijkstra(grafo, origem):
    dist = {no: math.inf for no in grafo}
    prev = {no: None for no in grafo}
    dist[origem] = 0
    fila = [(0, origem)]
    visitados = set()
    while fila:
        d_atual, u = heapq.heappop(fila)
        if u in visitados:
            continue
        visitados.add(u)
        for v, peso in grafo.get(u, []):
            novo_dist = d_atual + peso
            if novo_dist < dist[v]:
                dist[v] = novo_dist
                prev[v] = u
                heapq.heappush(fila, (novo_dist, v))
    return dist, prev


def reconstruir_caminho(prev, origem, destino):
    if prev.get(destino) is None and destino != origem:
        return None
    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        if atual == origem:
            break
        atual = prev[atual]
    caminho.reverse()
    if not caminho or caminho[0] != origem:
        return None
    return caminho


def pontos_relevantes(hub_inicial):
    pontos = {hub_inicial, HUB_A, HUB_B}
    pontos.update(b for b, _, _, _ in deliveries)
    return pontos


_dist_cache = {}
_prev_cache = {}


def preparar_caminhos(hub_inicial):
    for origem in pontos_relevantes(hub_inicial):
        d, p = dijkstra(GRAFO, origem)
        _dist_cache[origem] = d
        _prev_cache[origem] = p


def travel_cost(u, v):
    if u not in _dist_cache:
        d, p = dijkstra(GRAFO, u)
        _dist_cache[u] = d
        _prev_cache[u] = p
    return _dist_cache[u].get(v, math.inf)


def travel_path(u, v):
    if u not in _prev_cache:
        travel_cost(u, v)
    return reconstruir_caminho(_prev_cache[u], u, v)


def escolher_hub_inicial():
    candidatos = {}
    for hub in (HUB_A, HUB_B):
        d, _ = dijkstra(GRAFO, hub)
        candidatos[hub] = sum(d[b] for b, _, _, _ in deliveries)
    melhor = min(candidatos, key=candidatos.get)
    return melhor, candidatos


def calcular_score(bairro_atual, t_atual, entrega):
    bairro, janela_inicio, janela_fim, prioridade = entrega
    custo = travel_cost(bairro_atual, bairro)
    if custo == math.inf:
        return math.inf, math.inf, bairro, custo
    chegada_estimada = t_atual + custo
    atraso = max(0, chegada_estimada - janela_fim)
    folga = janela_fim - chegada_estimada
    urgencia = max(0, JANELA_REF_URGENCIA - folga) if folga >= 0 else 0
    score = (
        W_PRIORIDADE * (PRIORIDADE_MAX - prioridade)
        + W_CUSTO * custo
        + W_PENALIDADE_ATRASO * atraso
        - W_URGENCIA * urgencia
    )
    return score, custo, bairro, custo


def executar_turno():
    hub_inicial, comparacao_hubs = escolher_hub_inicial()
    preparar_caminhos(hub_inicial)
    print("VALIDAÇÃO DE ADJACÊNCIAS")
    mostrar_adjacencias("Centro")
    mostrar_adjacencias("Madureira")
    print("ESCOLHA DO HUB INICIAL")
    for hub, custo in comparacao_hubs.items():
        print(f"  Soma de distâncias do hub '{hub}' até as entregas: {custo} min")
    print(f"-> Hub inicial escolhido: {hub_inicial} " f"(menor custo agregado de deslocamento até as entregas)\n")
    t = 0
    bairro_atual = hub_inicial
    pendentes = list(deliveries)
    rota = [bairro_atual]
    log = []
    fora_da_janela = []
    print("LOG DE EXECUÇÃO DA HEURÍSTICA GULOSA")
    while pendentes:
        heap = []
        for entrega in pendentes:
            score, custo, bairro, custo_real = calcular_score(bairro_atual, t, entrega)
            heapq.heappush(heap, (score, custo, bairro, entrega))
        score, custo, bairro, entrega_escolhida = heapq.heappop(heap)
        if custo == math.inf:
            print(f"  [AVISO] Não há caminho de '{bairro_atual}' até " f"'{entrega_escolhida[0]}'. Entrega pulada.")
            pendentes.remove(entrega_escolhida)
            continue
        _, janela_inicio, janela_fim, prioridade = entrega_escolhida
        t_antes = t
        chegada = t + custo
        espera = max(0, janela_inicio - chegada)
        t_depois = chegada + espera
        dentro_da_janela = janela_inicio <= chegada <= janela_fim
        if espera > 0:
            dentro_da_janela = True
        status = "DENTRO da janela" if dentro_da_janela else "FORA da janela"
        if not dentro_da_janela:
            atraso = chegada - janela_fim
            fora_da_janela.append((bairro, chegada, atraso))
        log.append({"bairro": bairro, "t_antes": t_antes, "custo": custo, "espera": espera, "t_depois": t_depois, "status": status})
        print(f"  Entrega -> {bairro:12s} | t_antes={t_antes:5.0f} | " f"custo={custo:5.0f} | espera={espera:5.0f} | " f"t_depois={t_depois:5.0f} | janela=[{janela_inicio},{janela_fim}] " f"| {status}")
        bairro_atual = bairro
        t = t_depois
        rota.append(bairro_atual)
        pendentes.remove(entrega_escolhida)
    custo_a = travel_cost(bairro_atual, HUB_A)
    custo_b = travel_cost(bairro_atual, HUB_B)
    if custo_a <= custo_b:
        hub_final, custo_retorno = HUB_A, custo_a
    else:
        hub_final, custo_retorno = HUB_B, custo_b
    t += custo_retorno
    rota.append(hub_final)
    print(f"\n  Retorno ao hub '{hub_final}' | custo={custo_retorno:.0f} | " f"t_final={t:.0f}\n")
    print("RELATÓRIO FINAL")
    print("Rota completa:", " -> ".join(rota))
    print(f"Tempo total do turno: {t:.0f} minutos (desde 09:00)")
    if fora_da_janela:
        print("\nEntregas fora da janela:")
        for bairro, chegada, atraso in fora_da_janela:
            print(f"  - {bairro}: chegada em t={chegada:.0f} min " f"(atraso de {atraso:.0f} min)")
    else:
        print("\nTodas as entregas foram realizadas dentro da janela.")
    print("\nJustificativa técnica (NP-dificuldade):")
    print(
        "  O problema combina (1) escolha de ordem de visita a um conjunto de\n"
        "  pontos minimizando deslocamento total (análogo ao Problema do\n"
        "  Caixeiro Viajante com retorno opcional a dois hubs) e (2) janelas de\n"
        "  tempo por nó (Vehicle Routing Problem with Time Windows - VRPTW),\n"
        "  um problema classicamente NP-difícil. O espaço de soluções cresce\n"
        "  fatorialmente com o número de entregas (todas as permutações\n"
        "  possíveis de visita), tornando a busca exata inviável para\n"
        "  instâncias maiores. A heurística gulosa com heap aqui implementada\n"
        "  troca otimalidade garantida por uma solução rápida (O(n^2 log n)\n"
        "  no pior caso, n = nº de entregas) e de qualidade razoável, pois a\n"
        "  cada passo pondera prioridade, custo e risco de atraso - uma\n"
        "  aproximação aceitável para um cenário operacional do dia a dia."
    )
    print("\nDeterminismo no desempate:")
    print(
        "  O heap usa tuplas (score, custo_incremental, nome_do_bairro,\n"
        "  entrega). Python compara tuplas elemento a elemento; logo, se duas\n"
        "  entregas tiverem o MESMO score, vence a de menor custo de\n"
        "  deslocamento; se também empatarem em custo, vence a ordem\n"
        "  alfabética do nome do bairro. Isso garante que, para a mesma\n"
        "  entrada, o algoritmo sempre produza exatamente a mesma rota."
    )
    return rota, t, fora_da_janela, log


if __name__ == "__main__":
    executar_turno()