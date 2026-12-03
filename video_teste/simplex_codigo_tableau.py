"""Vídeo: código do Simplex (esquerda) executando no tableau (direita).

Problema inicial:  max 7x1 + 5x2  s.a.  2x1 + x2 <= 10,  x1 + 2x2 <= 8,  x >= 0.

Renderizar (dentro de video_teste/):
    FONTCONFIG_FILE=$PWD/fonts/fonts.conf \
        nix shell nixpkgs#manim -c manim -qh simplex_codigo_tableau.py SimplexCodigoTableau
"""
from fractions import Fraction as F

from manim import *

# ── Paleta ────────────────────────────────────────────────────────────────
C_ENTRA = YELLOW
C_SAI = "#FF7A7A"
C_PIVO = "#7CFC9A"
C_HL = "#3A5BA0"
C_DIM = GREY_B
MONO = "Cascadia Mono"   # fontes em ./fonts (carregadas via FONTCONFIG_FILE)


def mono(texto, font_size, **kw):
    """Text monoespaçado renderizado grande e reduzido: evita o espaçamento
    irregular entre letras que o Pango produz em tamanhos pequenos."""
    return Text(texto, font=MONO, font_size=4 * font_size, **kw).scale(0.25)

CODIGO = '''\
def simplex_maximizar(p, A, C):
    M, N = A.shape
    # 1) Tableau inicial em blocos
    T = np.zeros((M + 1, N + M + 1))
    T[:M, :N] = A
    T[:M, N:N + M] = np.eye(M)
    T[:M, -1] = C
    T[M, :N] = -p
    base = list(range(N, N + M))
    while True:
        # 2) ENTRA: custo mais negativo
        col = int(np.argmin(T[M, :-1]))
        if T[M, col] >= 0:
            break  # ótimo
        # 3) SAI: razão mínima (a > 0)
        razoes = T[:M, -1] / T[:M, col]
        lin = int(np.argmin(razoes))
        # 4) Pivoteamento (Gauss-Jordan)
        T[lin] /= T[lin, col]
        fatores = T[:, col].copy()
        fatores[lin] = 0
        T -= np.outer(fatores, T[lin])
        base[lin] = col
    return T, base'''

# Índices (0-based) das linhas do código
L_ZEROS, L_A, L_I, L_C, L_P, L_BASE = 3, 4, 5, 6, 7, 8
L_WHILE, L_ARGMIN, L_IF, L_BREAK = 9, 11, 12, 13
L_RAZOES, L_LIN = 15, 16
L_DIV, L_FAT, L_FAT0, L_OUTER, L_BASEUPD = 18, 19, 20, 21, 22
L_RETURN = 23

COLS = ["x1", "x2", "s1", "s2", "RHS"]
NOMES = ["x1", "x2", "s1", "s2"]


def fmt(v: F) -> str:
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    return f"{v.numerator}/{v.denominator}"


class SimplexCodigoTableau(Scene):
    # ── Geometria do tableau ─────────────────────────────────────────────
    CW = 0.85          # largura da coluna
    RH = 0.62          # altura da linha
    X0 = 1.2          # x da 1ª coluna numérica
    Y0 = 1.05          # y do cabeçalho

    def cpos(self, r, c):
        """r = -1 cabeçalho, 0..M-1 restrições, M linha Z. c = -1 rótulo, 0..4 colunas, 5 razão."""
        x = self.X0 + c * self.CW + (0.25 if c == 4 else 0) + (0.3 if c == 5 else 0)
        y = self.Y0 - (r + 1) * self.RH - (0.12 if r == 2 else 0)
        return np.array([x, y, 0])

    def num(self, v, r, c, color=WHITE):
        t = mono(fmt(v), 20, color=color)
        return t.move_to(self.cpos(r, c))

    # ── Código ───────────────────────────────────────────────────────────
    def line_rect(self, a, b=None):
        b = a if b is None else b
        ln = self.code.line_numbers
        top = ln[a].get_top()[1] + 0.05
        bot = ln[b].get_bottom()[1] - 0.05
        left = self.code.get_left()[0] + 0.05
        right = self.code.get_right()[0] - 0.05
        r = Rectangle(width=right - left, height=top - bot,
                      stroke_width=0, fill_color=C_HL, fill_opacity=0.55).set_z_index(1)
        return r.move_to([(left + right) / 2, (top + bot) / 2, 0])

    def hl(self, a, b=None, rt=0.4):
        self.play(Transform(self.hl_rect, self.line_rect(a, b)), run_time=rt)

    def status(self, msg, color=WHITE):
        new = Text(msg, font_size=24, color=color)
        if new.width > 6.6:
            new.scale_to_fit_width(6.6)
        new.move_to([3.4, -3.35, 0])
        self.play(FadeOut(self.status_txt, shift=UP * 0.2),
                  FadeIn(new, shift=UP * 0.2), run_time=0.45)
        self.status_txt = new

    # ── Cena ─────────────────────────────────────────────────────────────
    def construct(self):
        # Abertura: o problema
        titulo = Text("Simplex: código  ×  tableau", font_size=40)
        rotulos = VGroup(mono("max", 28), mono("s.a.", 28))
        corpo = VGroup(*[mono(t, 28) for t in
                         ["Z = 7x1 + 5x2", "2x1 + x2 ≤ 10", "x1 + 2x2 ≤ 8", "x1, x2 ≥ 0"]]
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        rotulos[1].next_to(corpo[1], LEFT, buff=0.3)
        rotulos[0].next_to(corpo[0], LEFT, buff=0.3).align_to(rotulos[1], LEFT)
        prob = VGroup(rotulos, corpo)
        VGroup(titulo, prob).arrange(DOWN, buff=0.7)
        self.play(Write(titulo))
        self.play(FadeIn(prob, shift=UP * 0.3))
        self.wait(1.5)

        prob_small = prob.copy().scale(0.62).to_corner(UR, buff=0.3)
        self.play(FadeOut(titulo), Transform(prob, prob_small))

        # Código na esquerda
        self.code = Code(
            code_string=CODIGO, language="python", formatter_style="monokai",
            background="window",
            paragraph_config={"font": MONO, "font_size": 24, "line_spacing": 0.55},
        )
        self.code.scale_to_fit_height(7.4).to_edge(LEFT, buff=0.2)
        if self.code.width > 6.6:
            self.code.scale_to_fit_width(6.6).to_edge(LEFT, buff=0.2)
        self.play(FadeIn(self.code, shift=RIGHT * 0.3), run_time=1)

        self.hl_rect = self.line_rect(0)
        self.hl_rect.set_opacity(0)
        self.hl_rect.set_z_index(1)
        self.code.code_lines.set_z_index(2)
        self.code.line_numbers.set_z_index(2)
        self.add(self.hl_rect)

        self.status_txt = Text("", font_size=24).move_to([3.4, -3.35, 0])
        self.add(self.status_txt)

        # Dados numéricos
        A = [[F(2), F(1)], [F(1), F(2)]]
        C = [F(10), F(8)]
        p = [F(7), F(5)]
        M, N = 2, 2

        # ── 1) Tableau inicial ───────────────────────────────────────────
        self.play(Transform(self.hl_rect, self.line_rect(L_ZEROS)), run_time=0.4)
        header = VGroup(*[mono(h, 20, color=C_DIM).move_to(self.cpos(-1, c))
                          for c, h in enumerate(COLS)])
        T = [[F(0)] * 5 for _ in range(3)]
        cells = [[self.num(0, r, c, color=GREY_D) for c in range(5)] for r in range(3)]
        grid_lines = VGroup(
            Line(self.cpos(-1, 0) + LEFT * 1.15 + DOWN * 0.31, self.cpos(-1, 4) + RIGHT * 0.5 + DOWN * 0.31,
                 stroke_width=1.5, color=C_DIM),
            Line(self.cpos(1, 0) + LEFT * 1.15 + DOWN * 0.37, self.cpos(1, 4) + RIGHT * 0.5 + DOWN * 0.37,
                 stroke_width=1.5, color=C_DIM),
            Line(self.cpos(-1, 4) + LEFT * 0.58 + UP * 0.3, self.cpos(2, 4) + LEFT * 0.58 + DOWN * 0.3,
                 stroke_width=1.5, color=C_DIM),
        )
        self.play(FadeIn(header), Create(grid_lines),
                  LaggedStart(*[FadeIn(m) for row in cells for m in row], lag_ratio=0.03))
        self.status("T = zeros(3, 5)", C_DIM)

        def fill(lines, coords, color):
            self.hl(lines)
            anims = []
            for (r, c), v in coords:
                T[r][c] = v
                new = self.num(v, r, c, color=color)
                anims.append(Transform(cells[r][c], new))
            self.play(*anims, run_time=0.7)

        fill(L_A, [((k, i), A[k][i]) for k in range(M) for i in range(N)], BLUE_B)
        fill(L_I, [((k, N + k), F(1)) for k in range(M)], TEAL_B)
        fill(L_C, [((k, 4), C[k]) for k in range(M)], GOLD_B)
        fill(L_P, [((M, i), -p[i]) for i in range(N)], RED_B)
        self.status("[ A | I | C ]  /  [ -p | 0 | 0 ]")
        self.wait(0.6)

        # Rótulos da base
        self.hl(L_BASE)
        base = [2, 3]
        labels = [mono(NOMES[b], 22, color=C_DIM).move_to(self.cpos(k, -1) + LEFT * 0.25)
                  for k, b in enumerate(base)]
        zlab = mono("Z", 22, color=C_DIM).move_to(self.cpos(2, -1) + LEFT * 0.25)
        self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in labels + [zlab]], lag_ratio=0.2))
        self.status("base = {s1, s2}   →   x = (0, 0),  Z = 0")
        self.wait(1)

        # Normaliza cores (tudo branco) antes das iterações
        self.play(*[c.animate.set_color(WHITE) for row in cells for c in row], run_time=0.4)

        # ── Iterações ────────────────────────────────────────────────────
        it = 0
        while True:
            it += 1
            self.hl(L_WHILE)
            it_txt = Text(f"iteração {it}", font_size=26, color=BLUE_B).move_to([3.4, 1.95, 0])
            if it == 1:
                self.it_label = it_txt
                self.play(FadeIn(it_txt))
            else:
                self.play(Transform(self.it_label, it_txt))

            # 2) argmin dos custos
            self.hl(L_ARGMIN)
            custos = T[M][:4]
            col = min(range(4), key=lambda j: (custos[j], j))
            zrow_box = SurroundingRectangle(VGroup(*cells[M][:4]), color=C_DIM, buff=0.08)
            self.play(Create(zrow_box), run_time=0.4)
            col_box = SurroundingRectangle(cells[M][col], color=C_ENTRA, buff=0.08)
            self.play(ReplacementTransform(zrow_box, col_box), run_time=0.5)

            self.hl(L_IF)
            if custos[col] >= 0:
                self.status(f"menor custo = {fmt(custos[col])} ≥ 0  →  ótimo!", C_PIVO)
                self.hl(L_BREAK)
                self.play(FadeOut(col_box))
                break
            self.status(f"custo {fmt(custos[col])} < 0  →  {NOMES[col]} entra", C_ENTRA)

            col_band = Rectangle(width=self.CW * 0.95, height=self.RH * 3 + 0.35,
                                 stroke_color=C_ENTRA, stroke_width=2,
                                 fill_color=C_ENTRA, fill_opacity=0.12)
            col_band.move_to((self.cpos(0, col) + self.cpos(2, col)) / 2)
            entra_tag = Text("entra", font_size=18, color=C_ENTRA).next_to(col_band, DOWN, buff=0.08)
            self.play(FadeOut(col_box), FadeIn(col_band), FadeIn(entra_tag), run_time=0.5)

            # 3) razão mínima
            self.hl(L_RAZOES)
            rhead = mono("razão", 20, color=C_DIM).move_to(self.cpos(-1, 5))
            ratios, rtexts = [], []
            for k in range(M):
                a = T[k][col]
                if a > 0:
                    ratios.append(T[k][4] / a)
                    s = f"{fmt(T[k][4])}÷{fmt(a)}={fmt(T[k][4] / a)}"
                else:
                    ratios.append(None)
                    s = "—"
                rtexts.append(mono(s, 18, color=C_DIM).move_to(self.cpos(k, 5) + RIGHT * 0.2))
            self.play(FadeIn(rhead), LaggedStart(*[FadeIn(t, shift=LEFT * 0.2) for t in rtexts], lag_ratio=0.3))

            self.hl(L_LIN)
            lin = min((k for k in range(M) if ratios[k] is not None), key=lambda k: ratios[k])
            left_x = self.cpos(lin, -1)[0] - 0.6
            right_x = self.cpos(lin, 4)[0] + 0.4
            row_band = Rectangle(width=right_x - left_x, height=self.RH * 0.9,
                                 stroke_color=C_SAI, stroke_width=2,
                                 fill_color=C_SAI, fill_opacity=0.12)
            row_band.move_to([(left_x + right_x) / 2, self.cpos(lin, 0)[1], 0])
            self.play(rtexts[lin].animate.set_color(C_SAI), FadeIn(row_band),
                      labels[lin].animate.set_color(C_SAI), run_time=0.5)
            self.status(f"mín. razão = {fmt(ratios[lin])}  →  {NOMES[base[lin]]} sai", C_SAI)
            self.wait(0.6)

            # 4) Pivoteamento
            piv = T[lin][col]
            piv_circ = Circle(radius=0.3, color=C_PIVO, stroke_width=4).move_to(cells[lin][col])
            self.play(Create(piv_circ), run_time=0.4)
            self.status(f"pivô = {fmt(piv)}", C_PIVO)

            self.hl(L_DIV)
            T[lin] = [v / piv for v in T[lin]]
            self.play(*[Transform(cells[lin][c], self.num(T[lin][c], lin, c, color=C_PIVO)) for c in range(5)],
                      run_time=0.8)
            self.status(f"linha {lin + 1} ÷ {fmt(piv)}")

            self.hl(L_FAT, L_FAT0)
            fatores = [T[r][col] for r in range(M + 1)]
            fatores[lin] = F(0)
            fhead = mono("fator", 20, color=ORANGE).move_to(self.cpos(-1, 5))
            fat_txt = VGroup(*[
                mono(fmt(fatores[r]), 20,
                     color=ORANGE if r != lin else GREY_D).move_to(self.cpos(r, 5))
                for r in range(M + 1)])
            self.play(FadeOut(rhead), FadeOut(VGroup(*rtexts)), FadeIn(fhead), FadeIn(fat_txt), run_time=0.5)
            self.status("fatores = coluna do pivô (0 na linha pivô)", ORANGE)

            self.hl(L_OUTER)
            anims = []
            for r in range(M + 1):
                if r == lin or fatores[r] == 0:
                    continue
                T[r] = [T[r][c] - fatores[r] * T[lin][c] for c in range(5)]
                for c in range(5):
                    anims.append(Transform(cells[r][c], self.num(T[r][c], r, c, color=ORANGE)))
            self.play(*anims, run_time=1.0)
            self.status("linhas -= fatores × linha pivô → coluna vira e_lin", ORANGE)
            self.wait(0.6)

            self.hl(L_BASEUPD)
            base[lin] = col
            new_lab = mono(NOMES[col], 22, color=C_ENTRA).move_to(labels[lin])
            self.play(Transform(labels[lin], new_lab), run_time=0.6)

            # Limpa marcações e mostra a solução corrente
            self.play(*[FadeOut(m) for m in [col_band, entra_tag, row_band, piv_circ, fat_txt, fhead]],
                      *[c.animate.set_color(WHITE) for row in cells for c in row],
                      labels[lin].animate.set_color(C_DIM), run_time=0.6)
            x = [F(0)] * 4
            for k, b in enumerate(base):
                x[b] = T[k][4]
            self.status(f"x = ({fmt(x[0])}, {fmt(x[1])}),  Z = {fmt(T[M][4])}")
            self.wait(1)

        # ── Resultado final ──────────────────────────────────────────────
        self.hl(L_RETURN)
        x = [F(0)] * 4
        for k, b in enumerate(base):
            x[b] = T[k][4]
        rhs_box = SurroundingRectangle(VGroup(*[cells[r][4] for r in range(M + 1)]), color=C_PIVO, buff=0.1)
        self.play(Create(rhs_box))
        final = VGroup(
            mono(f"x* = ({fmt(x[0])}, {fmt(x[1])})", 30, color=C_PIVO),
            mono(f"Z* = {fmt(T[M][4])}", 30, color=C_PIVO),
        ).arrange(DOWN, buff=0.15).move_to([3.4, -2.75, 0])
        self.play(FadeOut(self.status_txt), FadeIn(final, shift=UP * 0.2))
        sombra = Text("preços-sombra: s1 → 3,  s2 → 1", font_size=20, color=C_DIM).next_to(final, DOWN, buff=0.15)
        self.play(Indicate(cells[M][2], color=C_PIVO), Indicate(cells[M][3], color=C_PIVO), FadeIn(sombra))
        self.wait(2.5)
