from manim import *


class SimplexTeste(Scene):
    """Teste simples: região viável 2D e o simplex pulando de vértice em vértice."""

    def construct(self):
        title = Text("Simplex: andando pelos vértices", font_size=36).to_edge(UP)
        self.play(Write(title))

        axes = Axes(x_range=[0, 6, 1], y_range=[0, 6, 1], x_length=5, y_length=5,
                    tips=False).shift(DOWN * 0.4)
        self.play(Create(axes))

        pts = [(0, 0), (4, 0), (4, 2), (2, 4), (0, 4)]
        region = Polygon(*[axes.c2p(x, y) for x, y in pts],
                         color=BLUE, fill_opacity=0.3, stroke_width=3)
        self.play(DrawBorderThenFill(region))

        dot = Dot(axes.c2p(0, 0), color=YELLOW, radius=0.12)
        self.play(FadeIn(dot, scale=2))

        for x, y in [(4, 0), (4, 2), (2, 4)]:
            self.play(dot.animate.move_to(axes.c2p(x, y)), run_time=0.8)
            self.wait(0.2)

        best = Text("ótimo!", font_size=28, color=YELLOW).next_to(dot, UR, buff=0.15)
        self.play(Indicate(dot, scale_factor=1.6), Write(best))
        self.wait(1)
