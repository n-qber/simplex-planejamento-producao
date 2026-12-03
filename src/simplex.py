"""Método Simplex (forma tableau) para o problema de Planejamento de Produção.

    max  p^T x
    s.a. A x <= C,  x >= 0,  com C >= 0

Este arquivo é a fonte única do código: o notebook
`simplex_planejamento_producao.ipynb` é gerado a partir dos blocos marcados
com `# %% <nome>` abaixo, para que o Colab funcione sem depender deste arquivo.
"""

# %% imports
import time
from dataclasses import dataclass, field

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import linprog

# %% resultado
@dataclass
class ResultadoSimplex:
    """Resultado devolvido por `simplex_maximizar`."""

    x: np.ndarray | None          # solução ótima (variáveis de decisão)
    z: float | None               # valor ótimo da função objetivo
    iteracoes: int                # número de pivoteamentos realizados
    status: str                   # "Ótimo", "Ilimitado" ou "Limite de iterações"
    historico: list = field(default_factory=list)  # tableaux de cada iteração (opcional)


# %% tableau_df
def tableau_para_dataframe(tableau, base, N, M):
    """Converte o tableau NumPy numa tabela legível (pandas).

    Exemplo (problema inicial, N = M = 2, tableau T0 com as folgas na base):

        >>> T0 = np.array([[ 2,  1, 1, 0, 10],   # 2x1 +  x2 + s1      = 10
        ...                [ 1,  2, 0, 1,  8],   #  x1 + 2x2      + s2 =  8
        ...                [-7, -5, 0, 0,  0]],  #  Z - 7x1 - 5x2      =  0
        ...               dtype=float)
        >>> tableau_para_dataframe(T0, base=[2, 3], N=2, M=2)
             x1   x2   s1   s2   RHS
        s1  2.0  1.0  1.0  0.0  10.0
        s2  1.0  2.0  0.0  1.0   8.0
        Z  -7.0 -5.0  0.0  0.0   0.0

    `base` guarda o índice da coluna básica de cada linha: [2, 3] = [s1, s2].
    """
    colunas = [f"x{j + 1}" for j in range(N)] + [f"s{k + 1}" for k in range(M)] + ["RHS"]
    nomes = colunas[:-1]
    linhas = [nomes[b] for b in base] + ["Z"]
    return pd.DataFrame(tableau, index=linhas, columns=colunas)


# %% simplex
def simplex_maximizar(p, A, C, regra="dantzig", max_iter=10_000, registrar=False, tol=1e-9):
    """Resolve  max p^T x  s.a.  A x <= C,  x >= 0  (C >= 0) pelo Simplex tableau.

    Parâmetros
    ----------
    p : (N,)   lucro unitário de cada produto
    A : (M, N) consumo a_ki do recurso k pelo produto i
    C : (M,)   disponibilidade de cada recurso
    regra : "dantzig" (custo reduzido mais negativo) ou "bland" (menor índice,
            evita ciclagem)
    registrar : se True, guarda uma cópia do tableau a cada iteração
    """
    p = np.asarray(p, dtype=float)
    A = np.asarray(A, dtype=float)
    C = np.asarray(C, dtype=float)
    M, N = A.shape
    if np.any(C < 0):
        raise ValueError("Esta implementação requer C >= 0 (origem viável).")

    # 1) Tableau inicial em blocos:  [ A | I | C ]
    #                                [-p | 0 | 0 ]
    T = np.zeros((M + 1, N + M + 1))
    T[:M, :N] = A
    T[:M, N:N + M] = np.eye(M)
    T[:M, -1] = C
    T[M, :N] = -p

    base = list(range(N, N + M))  # começa com as folgas na base (x = 0)
    historico = []

    def registrar_estado(entra=None, sai=None):
        if registrar:
            historico.append({"tableau": T.copy(), "base": base.copy(),
                              "entra": entra, "sai": sai})

    for it in range(max_iter):
        custos = T[M, :-1]

        # 2) Teste de otimalidade e escolha de quem ENTRA na base
        if regra == "bland":
            candidatos = np.flatnonzero(custos < -tol)
            if candidatos.size == 0:
                break
            col = int(candidatos[0])
        else:
            col = int(np.argmin(custos))
            if custos[col] >= -tol:
                break

        # 3) Teste da razão mínima: quem SAI da base
        coluna = T[:M, col]
        positivos = coluna > tol
        if not np.any(positivos):
            registrar_estado(entra=col)
            return ResultadoSimplex(None, np.inf, it, "Ilimitado", historico)
        razoes = np.full(M, np.inf)
        razoes[positivos] = T[:M, -1][positivos] / coluna[positivos]
        lin = int(np.argmin(razoes))

        registrar_estado(entra=col, sai=lin)

        # 4) Pivoteamento (Gauss-Jordan vetorizado)
        T[lin] /= T[lin, col]
        fatores = T[:, col].copy()
        fatores[lin] = 0.0
        T -= np.outer(fatores, T[lin])
        base[lin] = col
    else:
        return ResultadoSimplex(None, None, max_iter, "Limite de iterações", historico)

    registrar_estado()
    sol = np.zeros(N + M)
    sol[base] = T[:M, -1]
    return ResultadoSimplex(sol[:N], float(T[M, -1]), it, "Ótimo", historico)


# %% gerador
def gerar_problema_aleatorio(N, M, seed=None, folga=(0.4, 0.8)):
    """Gera uma instância aleatória (sempre viável, pois C >= 0 e x = 0 é viável).

    - lucros p_i ~ U(1, 20)
    - consumos a_ki ~ U(0.5, 10)
    - capacidades C_k = (soma da linha k de A) * U(folga): assim nenhuma
      restrição é trivialmente frouxa nem impossível.
    """
    rng = np.random.default_rng(seed)
    p = rng.uniform(1.0, 20.0, size=N)
    A = rng.uniform(0.5, 10.0, size=(M, N))
    C = A.sum(axis=1) * rng.uniform(*folga, size=M)
    return p, A, C


# %% benchmark
def medir(N, M, repeticoes=5, seed_base=0):
    """Resolve `repeticoes` instâncias N x M e devolve médias de tempo e iterações.

    Cada instância é conferida contra o HiGHS (scipy.optimize.linprog).
    """
    tempos, iters, tempos_highs = [], [], []
    for r in range(repeticoes):
        p, A, C = gerar_problema_aleatorio(N, M, seed=seed_base + 1000 * N + 7 * M + r)

        t0 = time.perf_counter()
        res = simplex_maximizar(p, A, C)
        tempos.append((time.perf_counter() - t0) * 1e3)
        iters.append(res.iteracoes)

        t0 = time.perf_counter()
        ref = linprog(-p, A_ub=A, b_ub=C, method="highs")
        tempos_highs.append((time.perf_counter() - t0) * 1e3)

        assert res.status == "Ótimo" and np.isclose(res.z, -ref.fun, rtol=1e-6), \
            f"Divergência com HiGHS em N={N}, M={M}"

    return {
        "N": N, "M": M,
        "iteracoes": float(np.mean(iters)),
        "tempo_ms": float(np.median(tempos)),
        "tempo_highs_ms": float(np.median(tempos_highs)),
    }


def executar_varredura(pares, repeticoes=5):
    """Roda `medir` para cada (N, M) e devolve um DataFrame com os resultados."""
    linhas = []
    for N, M in pares:
        r = medir(N, M, repeticoes)
        linhas.append(r)
        print(f"N={N:4d}  M={M:4d} | iterações: {r['iteracoes']:7.1f} | "
              f"tempo: {r['tempo_ms']:9.3f} ms | HiGHS: {r['tempo_highs_ms']:7.3f} ms")
    return pd.DataFrame(linhas)


# %% klee_minty
def klee_minty(n):
    """Cubo de Klee-Minty: pior caso exponencial do Simplex com a regra de Dantzig.

        max  sum_j 2^(n-j) x_j
        s.a. 2 * sum_{j<i} 2^(i-j) x_j + x_i <= 5^i,   i = 1..n
    """
    p = np.array([2.0 ** (n - j) for j in range(1, n + 1)])
    A = np.zeros((n, n))
    for i in range(1, n + 1):
        for j in range(1, i):
            A[i - 1, j - 1] = 2.0 ** (i - j + 1)
        A[i - 1, i - 1] = 1.0
    C = np.array([5.0 ** i for i in range(1, n + 1)])
    return p, A, C
