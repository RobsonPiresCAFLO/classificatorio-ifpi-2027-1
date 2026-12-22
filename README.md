# Resultado Exame Classificatório 2027.1 – IFPI Campus Floriano

Site estático (GitHub Pages) com o resultado do Exame Classificatório 2027.1 do IFPI:

- **Início** (`index.html`): une os dois resultados e resume os números de Floriano.
- **Melhores de Floriano** (`floriano/`): pódio com os 3 primeiros de cada curso do Campus Floriano e a pontuação das 3 últimas colocações.
- **Comparativo Piauí** (`piaui/`): ranking da nota do 1º lugar entre os campi do IFPI que ofertam os mesmos cursos de Floriano, com a pontuação dos 3 últimos aprovados.

## Fontes

Listas oficiais de aprovados publicadas pela Comissão Organizadora em 22/12/2026, em `pdf/`:

- `lista_aprovados_classificatorio_2027.1_FLORIANO.pdf`
- `lista_aprovados_classificatorio_2027.1_GERAL.pdf`

## Como regenerar

Requer `pdftotext` (poppler-utils) e Python 3.

```bash
pdftotext -layout pdf/lista_aprovados_classificatorio_2027.1_FLORIANO.pdf floriano.txt
pdftotext -layout pdf/lista_aprovados_classificatorio_2027.1_GERAL.pdf geral.txt
python3 scripts/extrair_floriano.py floriano.txt dados/dados_floriano.json
python3 scripts/extrair_geral.py geral.txt dados/dados_geral.json
python3 scripts/gerar_floriano.py
python3 scripts/gerar_piaui.py
python3 scripts/gerar_inicio.py
```

## Critérios

- Pontuação = Língua Portuguesa (30) + Matemática (30).
- "Mesmo curso" = mesmo nome e mesma modalidade, em qualquer turno.
- Ofertas sem prova (demanda insuficiente) ficam fora do ranking e são citadas na página.
- Notas iguais dividem a mesma posição.
