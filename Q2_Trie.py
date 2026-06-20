from typing import Optional, List, Tuple


class _NoTrie:
    __slots__ = ("filhos", "fim_palavra", "peso")

    def __init__(self):
        self.filhos = {}
        self.fim_palavra = False
        self.peso: Optional[int] = None


class _MinHeapTopK:
    def __init__(self, k: int):
        self.k = k
        self._dados: List[tuple] = []

    def _chave(self, termo: str, peso: int) -> tuple:
        chave_alfabetica = tuple(-ord(c) for c in termo)
        return (peso, chave_alfabetica)

    def considerar(self, termo: str, peso: int) -> None:
        chave = self._chave(termo, peso)
        dados = self._dados

        if len(dados) < self.k:
            dados.append((chave, termo, peso))
            i = len(dados) - 1
            while i > 0:
                pai = (i - 1) >> 1
                if dados[i][0] < dados[pai][0]:
                    dados[i], dados[pai] = dados[pai], dados[i]
                    i = pai
                else:
                    break
            return

        if not dados or chave <= dados[0][0]:
            return

        dados[0] = (chave, termo, peso)
        n = len(dados)
        i = 0
        while True:
            esq = 2 * i + 1
            dir_ = esq + 1
            menor = i
            if esq < n and dados[esq][0] < dados[menor][0]:
                menor = esq
            if dir_ < n and dados[dir_][0] < dados[menor][0]:
                menor = dir_
            if menor == i:
                break
            dados[i], dados[menor] = dados[menor], dados[i]
            i = menor

    def extrair_ordenado(self) -> List[Tuple[str, int]]:
        itens = [(termo, peso) for _, termo, peso in self._dados]
        itens.sort(key=lambda par: (-par[1], par[0]))
        return itens


class BuscadorPrefixo:
    def __init__(self):
        self._raiz = _NoTrie()

    def inserir_termo(self, termo: str, peso: int) -> None:
        no = self._raiz
        for c in termo:
            filho = no.filhos.get(c)
            if filho is None:
                filho = _NoTrie()
                no.filhos[c] = filho
            no = filho

        if no.fim_palavra:
            if peso > no.peso:
                no.peso = peso
        else:
            no.fim_palavra = True
            no.peso = peso

    def _localizar_no(self, prefixo: str) -> Optional[_NoTrie]:
        no = self._raiz
        for c in prefixo:
            no = no.filhos.get(c)
            if no is None:
                return None
        return no

    def sugerir_top_k(self, prefixo: str, k: int) -> list:
        if k <= 0:
            return []

        no_prefixo = self._localizar_no(prefixo)
        if no_prefixo is None:
            return []

        heap_topk = _MinHeapTopK(k)
        pilha = [(no_prefixo, prefixo)]
        while pilha:
            atual, caminho = pilha.pop()
            if atual.fim_palavra:
                heap_topk.considerar(caminho, atual.peso)
            for caractere, filho in atual.filhos.items():
                pilha.append((filho, caminho + caractere))

        return [termo for termo, _ in heap_topk.extrair_ordenado()]


def teste_funcional():
    banco_de_palavras = [
        ("teclado", 45),
        ("tecnologia", 90),
        ("tecnico", 75),
        ("tecido", 30),
        ("computacao", 100),
        ("computador", 100),
        ("compilador", 85),
        ("complexo", 85),
        ("componente", 60),
        ("compartilhar", 95),
        ("comunidade", 70),
        ("comunismo", 10),
        ("copo", 40),
        ("carro", 55),
    ]

    buscador = BuscadorPrefixo()
    for termo, peso in banco_de_palavras:
        buscador.inserir_termo(termo, peso)

    casos = [
        ("tec", 3),
        ("comp", 5),
        ("co", 4),
        ("car", 5),
        ("zzz", 3),
    ]

    for prefixo, k in casos:
        resultado = buscador.sugerir_top_k(prefixo, k)
        print(f"sugerir_top_k('{prefixo}', {k}) -> {resultado}")

    buscador.inserir_termo("teclado", 20)
    buscador.inserir_termo("teclado", 99)
    print("\nApos atualizacoes de peso de 'teclado':")
    print(f"sugerir_top_k('tec', 4) -> {buscador.sugerir_top_k('tec', 4)}")


def teste_desempenho(n: int = 50_000):
    import random
    import string
    import time

    random.seed(7)
    termos = set()
    while len(termos) < n:
        tamanho = random.randint(3, 10)
        termo = "".join(random.choice(string.ascii_lowercase) for _ in range(tamanho))
        termos.add(termo)
    termos = list(termos)

    buscador = BuscadorPrefixo()

    inicio = time.perf_counter()
    for termo in termos:
        buscador.inserir_termo(termo, random.randint(1, 1000))

    prefixos_consulta = [t[:2] for t in termos[:1000]]
    for prefixo in prefixos_consulta:
        buscador.sugerir_top_k(prefixo, 10)
    fim = time.perf_counter()

    print(f"\nTeste de desempenho com n={n} termos inseridos")
    print(f"1000 consultas top-10 realizadas")
    print(f"Tempo total: {fim - inicio:.4f} s")


if __name__ == "__main__":
    print("Teste funcional")
    teste_funcional()
    print("\nTeste de desempenho (50.000 termos)")
    teste_desempenho()
