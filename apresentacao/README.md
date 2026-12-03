# Apresentação

Slides da apresentação de 03/12/2026.

- [`apresentacao.pdf`](apresentacao.pdf): os 17 slides em PDF.
- [`apresentacao.pptx`](apresentacao.pptx): os mesmos slides em PowerPoint, com as notas do apresentador. Cada slide é uma imagem, então o texto não é editável.

Fonte dos slides:

- `deck.json`: título, ordem dos slides, seções e fontes.
- `deck.css`: estilo compartilhado (paleta, tipografia, cards, tabelas).
- `slides/<id>.html`: um `<section>` por slide; o `<aside>` de cada um traz as notas do apresentador.

As figuras apontam para `../../images/`, as mesmas geradas pelo notebook. O QR code (`images/qr_colab.png`) abre o notebook no Google Colab.

Os arquivos são o formato de um deck de slides do Claude e não formam uma página HTML independente: cada slide depende do visualizador para montar a página e escalar para 1920 × 1080.
