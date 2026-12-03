<div align="center">

# Planejamento de Produção com o Método Simplex

**Projeto de programação: Problema 2, Programação Linear**<br>
Otimização Matemática · DC/CCET/UFSCar · Prof. Celso J. Villas Boas

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/n-qber/simplex-planejamento-producao/blob/main/simplex_planejamento_producao.ipynb)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-SciPy-013243?logo=numpy&logoColor=white)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)

</div>

---

Implementamos o **método Simplex na forma tableau**, do zero e com matrizes NumPy, para o problema de
planejamento de produção. Resolvemos o caso $2\times2$ pelo método gráfico e pelo Simplex à mão,
generalizamos para $N$ produtos e $M$ recursos e estudamos como tempo e iterações crescem com a dimensão.
Todos os resultados são conferidos contra o solver **HiGHS** (`scipy.optimize.linprog`).

## O problema

Uma indústria fabrica $N$ produtos com $M$ recursos limitados. O produto $i$ dá lucro $p_i$ e consome
$a_{ki}$ unidades do recurso $k$, que tem disponibilidade $C_k$:

$$
\max \sum_{i=1}^{N} p_i x_i
\quad \text{s.a.} \quad
\sum_{i=1}^{N} a_{ki} x_i \le C_k \ \ (k = 1,\dots,M), \qquad x_i \ge 0.
$$

**Problema inicial:** $\max\ 7x_1 + 5x_2$ s.a. $2x_1 + x_2 \le 10$, $x_1 + 2x_2 \le 8$, $x \ge 0$.

| Atividade | Onde está no notebook |
|---|---|
| **(a)** Método gráfico e método Simplex | Seções 2 e 3 (tableaux à mão) e conferência com o código |
| **(b)** Programa de PL de maximização | Seção 4, `simplex_maximizar` |
| **(c)** Generalização matricial para $N \times M$ | Seção 4 (tableau em blocos $[A \mid I \mid C]$) |
| **(d)** Problemas aleatórios de várias dimensões | Seção 5, `gerar_problema_aleatorio` |
| **(e)** Tempo, iterações e comportamento | Seção 6 (três varreduras e o pior caso de Klee-Minty) |

## Resultados

### (a) Problema inicial: $x^* = (4,\ 2)$, $Z^* = 38$

O Simplex sai da origem, passa pelo vértice $(5, 0)$ e chega ao ótimo $(4, 2)$ em **2 iterações**.
Os dois recursos ficam saturados, com preços-sombra 3 e 1.

<p align="center"><img src="images/metodo_grafico.png" width="560" alt="Método gráfico com o caminho do Simplex"></p>

### (e) Desempenho em problemas aleatórios ($N = M$)

<p align="center"><img src="images/benchmark_quadrado.png" width="900" alt="Tempo e iterações em função da dimensão"></p>

| $N = M$ | Iterações (média) | Iterações / $M$ | Tempo, nosso Simplex | Tempo, HiGHS |
|---:|---:|---:|---:|---:|
| 5 | 2,4 | 0,48 | 0,19 ms | 1,7 ms |
| 20 | 9,4 | 0,47 | 0,37 ms | 2,0 ms |
| 40 | 16,0 | 0,40 | 0,62 ms | 3,1 ms |
| 100 | 39,4 | 0,39 | 3,0 ms | 9,7 ms |
| 200 | 137,4 | 0,69 | 24,6 ms | 36,2 ms |
| 300 | 216,6 | 0,72 | 68,1 ms | 85,6 ms |

<sub>Exemplo de uma execução (5 instâncias por dimensão). Os tempos dependem do hardware.</sub>

- As **iterações** crescem de forma quase linear, em torno de $0{,}5\,M$, muito longe do número de vértices.
- O **tempo** cresce de forma polinomial (≈ $M^{2,4}$ medido), porque cada pivoteamento atualiza o tableau inteiro, de tamanho $(M+1)\times(N+M+1)$.

### (e) Variáveis vs. restrições, e o pior caso

<p align="center"><img src="images/benchmark_variaveis_restricoes.png" width="900" alt="Efeito separado de N e M"></p>

Aumentar só $N$ ou só $M$ eleva as iterações de forma parecida. O **tempo**, porém, é bem mais sensível
a $M$, porque cada restrição acrescenta uma linha **e** uma coluna de folga ao tableau.

<p align="center"><img src="images/klee_minty.png" width="560" alt="Klee-Minty: iterações exponenciais"></p>

No **cubo de Klee-Minty**, a regra de Dantzig visita todos os $2^n$ vértices ($2^n - 1$ iterações),
enquanto instâncias aleatórias de mesmo tamanho precisam de poucas iterações. O Simplex é exponencial
no pior caso, mas eficiente no caso típico.

## Como executar

**No Google Colab (recomendado):** clique no badge **Abrir no Colab** acima e use
*Ambiente de execução → Executar tudo*. Não é preciso instalar nada.

**Localmente:**

```bash
git clone https://github.com/n-qber/simplex-planejamento-producao.git
cd simplex-planejamento-producao
pip install -r requirements.txt
jupyter notebook simplex_planejamento_producao.ipynb
```

Para usar só o solver em outro código:

```python
import sys; sys.path.append("src")
from simplex import simplex_maximizar

res = simplex_maximizar(p=[7, 5], A=[[2, 1], [1, 2]], C=[10, 8])
print(res.x, res.z, res.iteracoes)   # [4. 2.] 38.0 2
```

## Estrutura do repositório

```
├── simplex_planejamento_producao.ipynb   # notebook principal (já executado)
├── src/simplex.py                        # solver, gerador de instâncias, benchmark, Klee-Minty
├── scripts/gerar_notebook.py             # gera o notebook a partir de src/simplex.py
├── images/                               # figuras geradas pelo notebook
└── requirements.txt
```

O código do notebook vem de `src/simplex.py`, para que o arquivo e o notebook nunca fiquem diferentes.
Para regenerar depois de editar o módulo:

```bash
python scripts/gerar_notebook.py
jupyter nbconvert --to notebook --execute --inplace simplex_planejamento_producao.ipynb
```

## Limitações

- Forma canônica apenas: $\max$, $Ax \le C$ com $C \ge 0$, para que a origem seja a base inicial.
  Restrições $\ge$, $=$ ou $C_k < 0$ exigiriam o método das **Duas Fases** ou o **Big-M**.
- Tableau **denso**: solvers industriais usam o Simplex revisado com fatoração LU esparsa, ou pontos interiores.

## Autores

- **Nicolas Queiroz Bertozzo**
- **Fernando Rizzi Vilalba**

Trabalho da disciplina *Otimização Matemática* (DC/CCET/UFSCar), Prof. Celso J. Villas Boas,
apresentado em 03 de dezembro de 2026.
