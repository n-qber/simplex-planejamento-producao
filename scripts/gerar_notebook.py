"""Gera `simplex_planejamento_producao.ipynb` a partir de `src/simplex.py`.

Uso (na raiz do repositório):
    python scripts/gerar_notebook.py
    jupyter nbconvert --to notebook --execute --inplace simplex_planejamento_producao.ipynb
"""

import re
from pathlib import Path

import nbformat as nbf

RAIZ = Path(__file__).resolve().parent.parent
REPO = "n-qber/simplex-planejamento-producao"
NOTEBOOK = "simplex_planejamento_producao.ipynb"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/{NOTEBOOK}"

# --- blocos de código vindos do módulo (fonte única) -------------------------
fonte = (RAIZ / "src" / "simplex.py").read_text(encoding="utf-8")
partes = re.split(r"^# %% (\w+)\n", fonte, flags=re.M)
BLOCO = {partes[i]: partes[i + 1].strip() + "\n" for i in range(1, len(partes), 2)}

cells = []


def md(texto):
    cells.append(nbf.v4.new_markdown_cell(texto.strip("\n")))


def code(texto):
    cells.append(nbf.v4.new_code_cell(texto.strip("\n")))


# =============================================================================
md(f"""
# Programação Linear: Planejamento de Produção com o Método Simplex

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB})

| | |
|---|---|
| **Disciplina** | Otimização Matemática (DC/CCET/UFSCar) |
| **Professor** | Celso J. Villas Boas |
| **Autores** | Nicolas Queiroz Bertozzo e Fernando Rizzi Vilalba |
| **Projeto** | Problema 2: Programação Linear, Planejamento de Produção |
| **Apresentação** | 03 de dezembro de 2026 |

**Sumário**

1. [Enunciado](#enunciado)
2. [(a) Método gráfico](#a-grafico)
3. [(a) Método Simplex à mão](#a-simplex)
4. [(b) e (c) Implementação matricial do Simplex](#bc)
5. [(d) Geração de problemas aleatórios](#d)
6. [(e) Tempo, iterações e comportamento do algoritmo](#e)
7. [Conclusões e limitações](#conclusoes)

> Para executar tudo: **Ambiente de execução → Executar tudo** (no Colab) ou *Run All* no Jupyter.
> Não é preciso instalar nada: NumPy, SciPy, Matplotlib e pandas já vêm no Colab.
""")

# =============================================================================
md(r"""
<a id="enunciado"></a>
## 1. Enunciado

Uma indústria fabrica $N$ produtos utilizando $M$ recursos limitados.
O produto $i$ proporciona lucro unitário $p_i$ e consome $a_{ki}$ unidades do recurso $k$.
A disponibilidade total desse recurso é $C_k$.

Definindo $x_i$ como a quantidade produzida do produto $i$, o problema é

$$
\max \sum_{i=1}^{N} p_i x_i \tag{7}
$$

sujeito a

$$
\sum_{i=1}^{N} a_{ki} x_i \le C_k, \qquad k = 1, \dots, M, \tag{8}
$$

$$
x_i \ge 0. \tag{9}
$$

**Problema inicial.** Considere dois produtos e dois recursos:

$$
\begin{aligned}
\max \quad & 7x_1 + 5x_2 \\
\text{sujeito a} \quad & 2x_1 + x_2 \le 10, \\
& x_1 + 2x_2 \le 8, \\
& x_1, x_2 \ge 0.
\end{aligned} \tag{10}
$$

**Atividades**

- **a)** Resolva o problema inicial pelo método gráfico e pelo método Simplex.
- **b)** Desenvolva um programa para resolver problemas de programação linear de maximização.
- **c)** Generalize a implementação para $N$ produtos e $M$ recursos, utilizando matrizes para representar as restrições.
- **d)** Gere problemas com diferentes números de variáveis e restrições. Utilize valores arbitrários para os lucros, consumos e capacidades.
- **e)** Investigue o tempo de execução, o número de iterações e o comportamento do algoritmo à medida que a dimensão do problema aumenta. Apresente gráficos comparativos.
""")

md("### Preparação do ambiente")
code(BLOCO["imports"] + """
import os
from IPython.display import display

os.makedirs("images", exist_ok=True)   # as figuras também são salvas em images/
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.linestyle": ":",
                     "grid.alpha": 0.6, "axes.spines.top": False, "axes.spines.right": False})
pd.set_option("display.precision", 4)
""")

# =============================================================================
md(r"""
<a id="a-grafico"></a>
## 2. (a) Método gráfico

Com só duas variáveis, a região viável pode ser desenhada no plano $(x_1, x_2)$.
Cada restrição vira uma reta; basta achar onde ela corta os eixos:

| Restrição | Corta o eixo $x_2$ ($x_1=0$) | Corta o eixo $x_1$ ($x_2=0$) |
|---|---|---|
| $2x_1 + x_2 = 10$ | $(0,\ 10)$ | $(5,\ 0)$ |
| $x_1 + 2x_2 = 8$ | $(0,\ 4)$ | $(8,\ 0)$ |

A região viável é o polígono abaixo das duas retas, no primeiro quadrante.
Pelo **Teorema Fundamental da Programação Linear**, se existe ótimo finito, ele está em um vértice.
O vértice de interseção sai do sistema $2x_1 + x_2 = 10$ e $x_1 + 2x_2 = 8$, que dá $x_1 = 4,\ x_2 = 2$.

| Vértice | $(x_1, x_2)$ | $Z = 7x_1 + 5x_2$ |
|---|---|---|
| $V_1$ (origem) | $(0, 0)$ | $0$ |
| $V_2$ | $(5, 0)$ | $35$ |
| $V_3$ (interseção) | $(4, 2)$ | **$38$ (ótimo)** |
| $V_4$ | $(0, 4)$ | $20$ |

No gráfico, as setas mostram o caminho que o Simplex percorre (seção 3): $V_1 \to V_2 \to V_3$.
""")

code(r'''
def plotar_metodo_grafico(salvar="images/metodo_grafico.png"):
    x1 = np.linspace(0, 6.5, 400)
    r1 = 10 - 2 * x1            # 2x1 +  x2 = 10
    r2 = (8 - x1) / 2           #  x1 + 2x2 = 8
    z_otimo = (38 - 7 * x1) / 5  # 7x1 + 5x2 = 38

    fig, ax = plt.subplots(figsize=(7.5, 6))
    ax.plot(x1, r1, color="#1f77b4", lw=2, label=r"$2x_1 + x_2 = 10$ (recurso 1)")
    ax.plot(x1, r2, color="#ff7f0e", lw=2, label=r"$x_1 + 2x_2 = 8$ (recurso 2)")

    vertices = np.array([[0, 0], [5, 0], [4, 2], [0, 4]])
    ax.fill(vertices[:, 0], vertices[:, 1], color="#2ca02c", alpha=0.22, label="Região viável")
    ax.plot(x1, z_otimo, "--", color="#d62728", lw=1.6, label=r"Curva de nível ótima $Z = 38$")

    for (vx, vy), z, dx, dy in [((0, 0), 0, 0.12, 0.2), ((5, 0), 35, -0.75, -0.72),
                                ((0, 4), 20, 0.12, 0.15), ((4, 2), 38, 0.15, 0.2)]:
        otimo = z == 38
        ax.scatter(vx, vy, s=80 if otimo else 45, color="#d62728" if otimo else "#333", zorder=5)
        ax.annotate(f"({vx}, {vy})\nZ = {z}", (vx + dx, vy + dy), fontsize=9,
                    color="#d62728" if otimo else "#333", fontweight="bold" if otimo else "normal")

    # caminho do Simplex: (0,0) -> (5,0) -> (4,2)
    for (xa, ya), (xb, yb), rotulo, (dx, dy) in [((0, 0), (5, 0), "iteração 1", (0.1, 0.15)),
                                                ((5, 0), (4, 2), "iteração 2", (-0.95, 0.0))]:
        ax.annotate("", xy=(xb, yb), xytext=(xa, ya),
                    arrowprops=dict(arrowstyle="-|>", color="#6a3d9a", lw=2.2, shrinkA=6, shrinkB=6))
        ax.text((xa + xb) / 2 + dx, (ya + yb) / 2 + dy, rotulo, color="#6a3d9a", fontsize=9)

    ax.set_xlim(-0.3, 6.5); ax.set_ylim(-0.9, 6.5)
    ax.set_xlabel(r"Quantidade do produto 1 ($x_1$)")
    ax.set_ylabel(r"Quantidade do produto 2 ($x_2$)")
    ax.set_title("Método gráfico: região viável, solução ótima e caminho do Simplex")
    ax.legend(loc="upper right", framealpha=0.95)
    fig.tight_layout()
    fig.savefig(salvar, dpi=150)
    plt.show()


plotar_metodo_grafico()
''')

# =============================================================================
md(r"""
<a id="a-simplex"></a>
## 3. (a) Método Simplex à mão

**Forma padrão.** Adicionamos uma variável de folga $s_k \ge 0$ a cada restrição (a sobra do recurso $k$)
e escrevemos a função objetivo como $Z - 7x_1 - 5x_2 = 0$:

$$
\begin{aligned}
2x_1 + x_2 + s_1 &= 10 \\
x_1 + 2x_2 + s_2 &= 8 \\
Z - 7x_1 - 5x_2 &= 0
\end{aligned}
$$

A solução básica inicial é $x_1 = x_2 = 0$, $s_1 = 10$, $s_2 = 8$ (o vértice da origem).

**Regras de cada iteração**

1. **Quem entra na base:** a coluna com o coeficiente mais negativo na linha $Z$ (regra de Dantzig).
2. **Quem sai da base:** a linha com a menor razão $\text{RHS}/a_{i,\text{col}}$, considerando só $a_{i,\text{col}} > 0$.
3. **Pivoteamento:** divide a linha do pivô pelo pivô e zera o resto da coluna (Gauss-Jordan).
4. **Parada:** quando não há coeficiente negativo na linha $Z$.

#### Iteração 0 (base $\{s_1, s_2\}$, vértice $(0,0)$, $Z=0$)

| Base | $x_1$ | $x_2$ | $s_1$ | $s_2$ | RHS | Razão |
|---|---|---|---|---|---|---|
| $s_1$ | **2** | 1 | 1 | 0 | 10 | $10/2 = 5$ ← menor |
| $s_2$ | 1 | 2 | 0 | 1 | 8 | $8/1 = 8$ |
| $Z$ | **−7** | −5 | 0 | 0 | 0 | |

Entra $x_1$ (−7 é o mais negativo), sai $s_1$ (menor razão). Pivô = 2.

#### Iteração 1 (base $\{x_1, s_2\}$, vértice $(5,0)$, $Z=35$)

$L_1 \leftarrow L_1/2$; $\quad L_2 \leftarrow L_2 - L_1$; $\quad L_Z \leftarrow L_Z + 7L_1$

| Base | $x_1$ | $x_2$ | $s_1$ | $s_2$ | RHS | Razão |
|---|---|---|---|---|---|---|
| $x_1$ | 1 | 0,5 | 0,5 | 0 | 5 | $5/0{,}5 = 10$ |
| $s_2$ | 0 | **1,5** | −0,5 | 1 | 3 | $3/1{,}5 = 2$ ← menor |
| $Z$ | 0 | **−1,5** | 3,5 | 0 | 35 | |

Ainda há −1,5 na linha $Z$: entra $x_2$, sai $s_2$. Pivô = 1,5.

#### Iteração 2 (base $\{x_1, x_2\}$, vértice $(4,2)$, $Z=38$)

$L_2 \leftarrow L_2/1{,}5$; $\quad L_1 \leftarrow L_1 - 0{,}5\,L_2$; $\quad L_Z \leftarrow L_Z + 1{,}5\,L_2$

| Base | $x_1$ | $x_2$ | $s_1$ | $s_2$ | RHS |
|---|---|---|---|---|---|
| $x_1$ | 1 | 0 | 2/3 | −1/3 | 4 |
| $x_2$ | 0 | 1 | −1/3 | 2/3 | 2 |
| $Z$ | 0 | 0 | 3 | 1 | **38** |

Nenhum coeficiente negativo na linha $Z$: **ótimo**.

$$
\boxed{x_1^* = 4,\quad x_2^* = 2,\quad Z^* = 38}
$$

Como $s_1 = s_2 = 0$, os dois recursos são usados por inteiro. Os coeficientes 3 e 1 das folgas na linha $Z$
são os **preços-sombra**: uma unidade a mais do recurso 1 aumentaria o lucro em 3, e uma do recurso 2, em 1.
""")

# =============================================================================
md(r"""
<a id="bc"></a>
## 4. (b) e (c) Implementação matricial do Simplex

Na forma matricial, o problema tem um vetor de lucros $\mathbf{p} \in \mathbb{R}^N$,
uma matriz de consumos $\mathbf{A} \in \mathbb{R}^{M \times N}$ (com $A_{ki} = a_{ki}$)
e um vetor de capacidades $\mathbf{C} \in \mathbb{R}^M$:

$$
\max\ \mathbf{p}^\top \mathbf{x} \quad \text{s.a.} \quad \mathbf{A}\mathbf{x} \le \mathbf{C},\ \ \mathbf{x} \ge \mathbf{0}.
$$

O tableau inicial é montado em blocos, com as folgas formando a identidade:

$$
T_0 = \left[\begin{array}{cc|c}
\mathbf{A}_{M \times N} & \mathbf{I}_{M} & \mathbf{C} \\ \hline
-\mathbf{p}^\top & \mathbf{0}^\top & 0
\end{array}\right]
\in \mathbb{R}^{(M+1) \times (N+M+1)}
$$

**Exemplo (problema inicial, $N = M = 2$).** Para $\max\ 7x_1 + 5x_2$ s.a. $2x_1 + x_2 \le 10$, $x_1 + 2x_2 \le 8$:

$$
\mathbf{p} = \begin{bmatrix} 7 \\ 5 \end{bmatrix}, \qquad
\mathbf{A} = \begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}, \qquad
\mathbf{C} = \begin{bmatrix} 10 \\ 8 \end{bmatrix}
$$

Cada bloco ocupa o seu lugar no tableau: $\mathbf{A}$ nas colunas de $x$, a identidade nas colunas das folgas,
$\mathbf{C}$ no lado direito e $-\mathbf{p}^\top$ na linha $Z$:

$$
T_0 = \left[\begin{array}{cc|cc|c}
\overset{x_1}{2} & \overset{x_2}{1} & \overset{s_1}{1} & \overset{s_2}{0} & \overset{\text{RHS}}{10} \\
1 & 2 & 0 & 1 & 8 \\ \hline
-7 & -5 & 0 & 0 & 0
\end{array}\right]
\begin{array}{l} \leftarrow s_1 \\ \leftarrow s_2 \\ \leftarrow Z \end{array}
\in \mathbb{R}^{3 \times 5}
$$

O pivoteamento é uma única operação matricial: depois de normalizar a linha do pivô $\ell$,
$T \leftarrow T - \mathbf{f}\,T_\ell$, onde $\mathbf{f}$ é a coluna do pivô (com $f_\ell = 0$).

**No exemplo**, a 1ª iteração tem pivô na linha $\ell = 1$, coluna $x_1$. Dividindo a linha 1 por 2,
$T_\ell = \begin{bmatrix} 1 & 0{,}5 & 0{,}5 & 0 & 5 \end{bmatrix}$ e $\mathbf{f} = (0,\ 1,\ -7)^\top$, então

$$
T_1 =
\underbrace{\left[\begin{array}{cccc|c}
1 & 0{,}5 & 0{,}5 & 0 & 5 \\
1 & 2 & 0 & 1 & 8 \\
-7 & -5 & 0 & 0 & 0
\end{array}\right]}_{\text{linha 1 já dividida}}
-
\begin{bmatrix} 0 \\ 1 \\ -7 \end{bmatrix}
\begin{bmatrix} 1 & 0{,}5 & 0{,}5 & 0 & 5 \end{bmatrix}
=
\left[\begin{array}{cccc|c}
1 & 0{,}5 & 0{,}5 & 0 & 5 \\
0 & 1{,}5 & -0{,}5 & 1 & 3 \\
0 & -1{,}5 & 3{,}5 & 0 & 35
\end{array}\right],
$$

que é exatamente o tableau da Iteração 1 feito à mão na Seção 3.

A mesma função resolve o problema $2 \times 2$ e qualquer problema $N \times M$, o que cobre os itens (b) e (c).
Ela aceita também a **regra de Bland** (entra a primeira coluna negativa), que evita ciclagem em problemas degenerados.
""")

code(BLOCO["resultado"] + "\n\n" + BLOCO["tableau_df"])
code(BLOCO["simplex"])

md(r"""
### Conferindo o item (a) com o programa

Com `registrar=True`, a função guarda o tableau de cada iteração. Os valores batem com as tabelas feitas à mão.
""")

code(r'''
p = [7, 5]
A = [[2, 1],
     [1, 2]]
C = [10, 8]

res = simplex_maximizar(p, A, C, registrar=True)
nomes = ["x1", "x2", "s1", "s2"]

for k, passo in enumerate(res.historico):
    print(f"\nIteração {k}")
    display(tableau_para_dataframe(passo["tableau"], passo["base"], N=2, M=2))
    if passo["entra"] is not None:
        print(f"  entra: {nomes[passo['entra']]}   sai: {nomes[passo['base'][passo['sai']]]}")

print(f"\nStatus: {res.status} | x* = {res.x} | Z* = {res.z} | iterações = {res.iteracoes}")
''')

code(r'''
# Validação contra um solver profissional (HiGHS, via SciPy) e um caso ilimitado
ref = linprog(-np.array(p), A_ub=A, b_ub=C, method="highs")
print("HiGHS     -> x* =", ref.x, "| Z* =", -ref.fun)
print("Bland     ->", simplex_maximizar(p, A, C, regra="bland"))

# max x1 + x2  s.a.  x1 - x2 <= 1: x2 pode crescer sem limite
print("Ilimitado ->", simplex_maximizar([1, 1], [[1, -1]], [1]).status)
''')

md(r"""
### Animação: o código executando no tableau

O vídeo abaixo (feito com [Manim](https://www.manim.community/)) mostra, lado a lado, cada linha de
`simplex_maximizar` (numa versão condensada, sem a regra de Bland e o caso ilimitado) e o efeito dela no
tableau do problema inicial: montagem de $T_0$ em blocos, escolha de quem entra e de quem sai, pivoteamento
e o ótimo $x^* = (4, 2)$, $Z^* = 38$. O código da animação está em `video_teste/simplex_codigo_tableau.py`.
""")

code(rf'''
import os
import urllib.request
from IPython.display import Video

VIDEO = "video_teste/media/videos/simplex_codigo_tableau/1080p60/SimplexCodigoTableau.mp4"
if not os.path.exists(VIDEO):  # no Colab o repositório não está no disco: baixa do GitHub
    url = "https://github.com/{REPO}/raw/main/" + VIDEO
    VIDEO = "SimplexCodigoTableau.mp4"
    urllib.request.urlretrieve(url, VIDEO)

Video(VIDEO, embed=True, width=900)
''')

# =============================================================================
md(r"""
<a id="d"></a>
## 5. (d) Geração de problemas aleatórios

Para estudar o algoritmo em escala, geramos instâncias com valores arbitrários:

- lucros $p_i \sim \mathcal{U}(1, 20)$;
- consumos $a_{ki} \sim \mathcal{U}(0{,}5;\ 10)$;
- capacidades $C_k = \big(\sum_i a_{ki}\big)\cdot u_k$, com $u_k \sim \mathcal{U}(0{,}4;\ 0{,}8)$.

Como $C \ge 0$, a origem $x = 0$ é sempre viável. Como todo $a_{ki} > 0$, a região é limitada.
Escalar $C_k$ pela soma da linha evita restrições que nunca ficam ativas, ou que são apertadas demais.
As sementes são fixas, então os resultados são reprodutíveis.
""")

code(BLOCO["gerador"])

code(r'''
p, A, C = gerar_problema_aleatorio(N=4, M=3, seed=1)
display(pd.DataFrame(A, index=[f"recurso {k+1}" for k in range(3)],
                     columns=[f"produto {i+1}" for i in range(4)]).assign(C=C))
print("lucros p =", p.round(2))
r = simplex_maximizar(p, A, C)
print(f"{r.status}: x* = {r.x.round(4)}, Z* = {r.z:.4f}, em {r.iteracoes} iterações")
''')

# =============================================================================
md(r"""
<a id="e"></a>
## 6. (e) Tempo de execução, iterações e comportamento do algoritmo

**Metodologia**

- Para cada dimensão $(N, M)$, resolvemos 5 instâncias aleatórias.
- Reportamos a **média** das iterações e a **mediana** do tempo, que é menos sensível a ruído do sistema.
- **Toda** instância é conferida contra o HiGHS (`scipy.optimize.linprog`): se o ótimo divergir, o `assert` falha.
- Medimos também o tempo do HiGHS, como referência de um solver industrial.

Fazemos três varreduras:

1. **Quadrada:** $N = M$ crescendo de 5 a 300.
2. **Só variáveis:** $M = 50$ fixo e $N$ variando.
3. **Só restrições:** $N = 50$ fixo e $M$ variando.

> ⚠️ Os tempos dependem do computador (CPU e versão do NumPy). No Colab eles variam a cada execução,
> mas as tendências se mantêm.
""")

code(BLOCO["benchmark"])

md("### 6.1 Varredura quadrada ($N = M$)")
code(r'''
dims = [5, 10, 20, 40, 60, 80, 100, 150, 200, 300]
df_quad = executar_varredura([(d, d) for d in dims])
df_quad["iteracoes/M"] = df_quad["iteracoes"] / df_quad["M"]
display(df_quad)
''')

code(r'''
def inclinacao_loglog(x, y):
    """Expoente b do ajuste y ~ a * x^b (regressão linear em escala log-log)."""
    return np.polyfit(np.log(x), np.log(y), 1)[0]


def plotar_quadrado(df, salvar="images/benchmark_quadrado.png"):
    d = df["M"].to_numpy()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    b = inclinacao_loglog(d[d >= 40], df["tempo_ms"][d >= 40])
    ax1.loglog(d, df["tempo_ms"], "o-", lw=2, color="#1f77b4",
               label=f"Simplex tableau (nosso), tempo ~ $M^{{{b:.2f}}}$")
    ax1.loglog(d, df["tempo_highs_ms"], "s--", lw=1.6, color="#7f7f7f", label="HiGHS (SciPy)")
    ax1.set_title("Tempo de execução (mediana)")
    ax1.set_xlabel("Dimensão $N = M$"); ax1.set_ylabel("Tempo (ms), escala log")
    ax1.legend()

    ax2.plot(d, df["iteracoes"], "s-", lw=2, color="#2ca02c", label="Iterações médias")
    ax2.plot(d, 0.5 * d, "--", color="#d62728", lw=1.4, label="Referência $0{,}5\\,M$")
    ax2.set_title("Número de iterações (pivoteamentos)")
    ax2.set_xlabel("Dimensão $N = M$"); ax2.set_ylabel("Iterações")
    ax2.legend()

    fig.suptitle("Simplex em problemas aleatórios quadrados", fontsize=13)
    fig.tight_layout()
    fig.savefig(salvar, dpi=150)
    plt.show()


plotar_quadrado(df_quad)
''')

md(r"""
### 6.2 Variando só o número de variáveis ou só o de restrições

Aqui separamos os dois efeitos que a varredura quadrada mistura.
""")

code(r'''
fixo = 50
valores = [10, 25, 50, 100, 200, 400]

print(f"--- N variando, M = {fixo} ---")
df_N = executar_varredura([(n, fixo) for n in valores])
print(f"\n--- M variando, N = {fixo} ---")
df_M = executar_varredura([(fixo, m) for m in valores])
''')

code(r'''
def plotar_varreduras(df_N, df_M, fixo, salvar="images/benchmark_variaveis_restricoes.png"):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    estilos = [(df_N, "N", f"N varia (M = {fixo})", "#1f77b4", "o"),
               (df_M, "M", f"M varia (N = {fixo})", "#ff7f0e", "s")]

    for df, col, rotulo, cor, marca in estilos:
        ax1.plot(df[col], df["iteracoes"], marker=marca, lw=2, color=cor, label=rotulo)
        ax2.loglog(df[col], df["tempo_ms"], marker=marca, lw=2, color=cor, label=rotulo)

    ax1.set_title("Iterações médias")
    ax1.set_xlabel("Dimensão que varia (N ou M)"); ax1.set_ylabel("Iterações")
    ax1.legend()
    ax2.set_title("Tempo de execução (mediana)")
    ax2.set_xlabel("Dimensão que varia (N ou M)"); ax2.set_ylabel("Tempo (ms), escala log")
    ax2.legend()

    fig.suptitle("Efeito separado do número de variáveis e do número de restrições", fontsize=13)
    fig.tight_layout()
    fig.savefig(salvar, dpi=150)
    plt.show()


plotar_varreduras(df_N, df_M, fixo)
display(pd.concat([df_N.assign(varredura="N varia"), df_M.assign(varredura="M varia")],
                  ignore_index=True))
''')

md(r"""
### 6.3 Pior caso: o cubo de Klee-Minty

Em problemas aleatórios o Simplex é rápido, mas **não é polinomial no pior caso**.
Klee e Minty (1972) construíram um cubo deformado em $n$ dimensões no qual a regra de Dantzig
visita **todos os $2^n$ vértices**, ou seja, faz $2^n - 1$ iterações:

$$
\max \sum_{j=1}^{n} 2^{\,n-j} x_j \quad \text{s.a.} \quad
2\sum_{j=1}^{i-1} 2^{\,i-j} x_j + x_i \le 5^{\,i},\quad i = 1,\dots,n, \qquad x \ge 0.
$$
""")

code(BLOCO["klee_minty"])

code(r'''
def plotar_klee_minty(ns=range(2, 13), salvar="images/klee_minty.png"):
    ns = list(ns)
    it_km, it_rand = [], []
    for n in ns:
        p, A, C = klee_minty(n)
        r = simplex_maximizar(p, A, C)
        assert r.z == 5.0 ** n
        it_km.append(r.iteracoes)
        it_rand.append(np.mean([simplex_maximizar(*gerar_problema_aleatorio(n, n, seed=s)).iteracoes
                                for s in range(20)]))

    display(pd.DataFrame({"n": ns, "Klee-Minty": it_km, "2^n - 1": [2**n - 1 for n in ns],
                          "aleatório (média)": it_rand}).set_index("n"))

    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.semilogy(ns, it_km, "o-", lw=2, color="#d62728", label="Klee-Minty (regra de Dantzig)")
    ax.semilogy(ns, [2**n - 1 for n in ns], ":", color="#333", label="$2^n - 1$")
    ax.semilogy(ns, it_rand, "s-", lw=2, color="#2ca02c", label="Instâncias aleatórias $n \\times n$")
    ax.set_title("Pior caso exponencial vs. caso típico")
    ax.set_xlabel("Número de variáveis = número de restrições ($n$)")
    ax.set_ylabel("Iterações (escala log)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(salvar, dpi=150)
    plt.show()


plotar_klee_minty()
''')

# =============================================================================
md(r"""
<a id="conclusoes"></a>
## 7. Conclusões e limitações

A célula abaixo calcula os expoentes de crescimento a partir dos dados medidos nesta execução.
""")

code(r'''
d = df_quad["M"].to_numpy()
grande = d >= 40
print(f"Iterações   ~ M^{inclinacao_loglog(d[grande], df_quad['iteracoes'][grande]):.2f}"
      f"   (razão iterações/M média: {df_quad['iteracoes/M'][grande].mean():.2f})")
print(f"Tempo       ~ M^{inclinacao_loglog(d[grande], df_quad['tempo_ms'][grande]):.2f}")
print(f"N varia (M fixo): iterações de {df_N['iteracoes'].iloc[0]:.0f} a {df_N['iteracoes'].iloc[-1]:.0f}")
print(f"M varia (N fixo): iterações de {df_M['iteracoes'].iloc[0]:.0f} a {df_M['iteracoes'].iloc[-1]:.0f}")
''')

md(r"""
**Problema inicial (a).** Os métodos gráfico e Simplex concordam: $x^* = (4, 2)$ e $Z^* = 38$.
O Simplex sai da origem, passa por $(5,0)$ e chega a $(4,2)$ em **2 iterações**.
Os dois recursos ficam saturados, com preços-sombra 3 e 1.

**Iterações.** Em instâncias aleatórias densas, o número de iterações cresce de forma **aproximadamente
linear** na dimensão, perto de $0{,}5\,M$ na varredura quadrada, com leve tendência superlinear nas
maiores dimensões. Isso está muito longe do número de vértices, que pode chegar a $\binom{N+M}{M}$.
Esse comportamento típico é o que torna o Simplex tão usado na prática.

**Variáveis vs. restrições.** Separando os efeitos, as **iterações** crescem de modo parecido
quando aumentamos só $N$ ou só $M$, e de forma sublinear depois que uma dimensão passa a outra.
Já o **tempo** é bem mais sensível a $M$: cada restrição nova acrescenta uma linha **e** uma coluna
(a folga) ao tableau. Por isso, com $M = 400$ cada pivoteamento é muito mais caro do que com $N = 400$.

**Tempo.** Cada pivoteamento atualiza o tableau inteiro, de tamanho $(M+1)\times(N+M+1)$, e custa
$O(M(N+M))$. Multiplicado por $O(M)$ iterações, o tempo cresce de forma **polinomial**,
entre quadrática e cúbica (veja os expoentes medidos acima).

**Comparação com o HiGHS.** Em problemas pequenos, o nosso tableau em NumPy é mais rápido, porque o
HiGHS tem um custo fixo de preparação. Conforme a dimensão cresce, a diferença diminui, e com muitas
restrições o HiGHS passa à frente.

**Pior caso.** O cubo de Klee-Minty mostra que, com a regra de Dantzig, o Simplex pode fazer
$2^n - 1$ iterações. O algoritmo é exponencial no pior caso, embora seja rápido no caso típico.

**Limitações desta implementação**

- Assume a forma canônica $\max$, $Ax \le C$ com $C \ge 0$, para que a origem seja uma base viável inicial.
  Restrições $\ge$, $=$ ou $C_k < 0$ exigiriam o **método das Duas Fases** ou o **Big-M**.
- Usa tableau **denso**: para problemas grandes e esparsos, solvers reais (como o HiGHS) usam o
  **Simplex revisado** com fatoração LU esparsa, ou **pontos interiores**. Por isso o HiGHS escala melhor.
- Os tempos medidos dependem do hardware. Para reproduzir na sua máquina, basta rodar o notebook de novo.
""")

# =============================================================================
nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
    "colab": {"provenance": [], "toc_visible": True},
}
nbf.write(nb, RAIZ / NOTEBOOK)
print(f"Notebook gerado: {RAIZ / NOTEBOOK} ({len(cells)} células)")
