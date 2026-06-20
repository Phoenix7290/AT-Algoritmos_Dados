from typing import Optional, List, Tuple


class MinHeap:
    def __init__(self):
        self._dados: List[tuple] = []

    def __len__(self) -> int:
        return len(self._dados)

    def vazio(self) -> bool:
        return not self._dados

    def push(self, item: tuple) -> None:
        dados = self._dados
        dados.append(item)
        i = len(dados) - 1
        while i > 0:
            pai = (i - 1) >> 1
            if dados[i] < dados[pai]:
                dados[i], dados[pai] = dados[pai], dados[i]
                i = pai
            else:
                break

    def pop(self) -> tuple:
        dados = self._dados
        if not dados:
            raise IndexError("pop em heap vazia")
        topo = dados[0]
        ultimo = dados.pop()
        n = len(dados)
        if n:
            dados[0] = ultimo
            i = 0
            while True:
                esq = 2 * i + 1
                dir_ = esq + 1
                menor = i
                if esq < n and dados[esq] < dados[menor]:
                    menor = esq
                if dir_ < n and dados[dir_] < dados[menor]:
                    menor = dir_
                if menor == i:
                    break
                dados[i], dados[menor] = dados[menor], dados[i]
                i = menor
        return topo


class AgendadorOtimizado:
    def __init__(self):
        self._heap = MinHeap()
        self.ultima_tecnologia: Optional[str] = None

    def adicionar_tarefa(self, id_tarefa: str, tempo: int, tecnologia: str) -> None:
        prioridade_otimista = tempo
        self._heap.push((prioridade_otimista, id_tarefa, tempo, tecnologia))

    def executar_proxima(self, tecnologia_atual: Optional[str], penalidade: int) -> Optional[str]:
        while not self._heap.vazio():
            prioridade_armazenada, id_tarefa, tempo, tecnologia = self._heap.pop()

            if tecnologia_atual is None or tecnologia == tecnologia_atual:
                prioridade_real = tempo
            else:
                prioridade_real = tempo + penalidade

            if prioridade_real == prioridade_armazenada:
                self.ultima_tecnologia = tecnologia
                return id_tarefa

            self._heap.push((prioridade_real, id_tarefa, tempo, tecnologia))

        return None


def teste_funcional():
    tarefas_iniciais = [
        ("T1", 15, "Python"),
        ("T2", 8, "Java"),
        ("T3", 22, "Docker"),
        ("T4", 5, "Java"),
        ("T5", 12, "Python"),
        ("T6", 18, "Docker"),
        ("T7", 4, "C++"),
    ]

    agendador = AgendadorOtimizado()
    for id_t, tempo, tec in tarefas_iniciais:
        agendador.adicionar_tarefa(id_t, tempo, tec)

    PENALIDADE_SETUP = 6
    tecnologia_atual = None
    ordem_execucao: List[Tuple[str, str]] = []

    while True:
        proxima = agendador.executar_proxima(tecnologia_atual, PENALIDADE_SETUP)
        if proxima is None:
            break
        ordem_execucao.append((proxima, agendador.ultima_tecnologia))
        tecnologia_atual = agendador.ultima_tecnologia

    print("Ordem de execucao (id_tarefa, tecnologia):")
    for id_t, tec in ordem_execucao:
        print(f"  {id_t} ({tec})")


def teste_desempenho(n: int = 50_000):
    import random
    import time

    random.seed(42)
    tecnologias = ["Python", "Java", "Docker", "C++", "Go", "Rust"]

    agendador = AgendadorOtimizado()

    inicio = time.perf_counter()

    for i in range(n):
        agendador.adicionar_tarefa(
            f"T{i}",
            random.randint(1, 100),
            random.choice(tecnologias),
        )

    tecnologia_atual = None
    PENALIDADE_SETUP = 10
    executadas = 0
    while True:
        proxima = agendador.executar_proxima(tecnologia_atual, PENALIDADE_SETUP)
        if proxima is None:
            break
        tecnologia_atual = agendador.ultima_tecnologia
        executadas += 1

    fim = time.perf_counter()
    tempo_total = fim - inicio

    print(f"\nTeste de desempenho com n={n}")
    print(f"Tarefas executadas: {executadas}")
    print(f"Tempo total (adicionar + executar todas): {tempo_total:.4f} s")
    print(f"Requisito (<0.5s): {'OK' if tempo_total < 0.5 else 'FALHOU'}")


if __name__ == "__main__":
    print("Teste funcional (dados do enunciado)")
    teste_funcional()
    print("\nTeste de desempenho (50.000 itens)")
    teste_desempenho()
