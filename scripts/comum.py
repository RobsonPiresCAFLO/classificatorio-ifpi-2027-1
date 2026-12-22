"""Partes comuns das páginas do site (navegação entre as páginas e links dos PDFs)."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent  # pasta do site (raiz do repositório)

PDF_FLORIANO = "pdf/lista_aprovados_classificatorio_2027.1_FLORIANO.pdf"
PDF_GERAL = "pdf/lista_aprovados_classificatorio_2027.1_GERAL.pdf"

PAGINAS = [
    ("inicio", "", "🏠 Início"),
    ("floriano", "floriano/", "🏆 Melhores de Floriano"),
    ("piaui", "piaui/", "📍 Comparativo Piauí"),
]

CSS_NAV = """
  .abas { background: #fff; border-bottom: 1px solid #e3e9e5; position: sticky; top: 0; z-index: 10; }
  .abas-in { max-width: 1200px; margin: 0 auto; padding: 0 12px; display: flex; gap: 4px;
             overflow-x: auto; scrollbar-width: none; }
  .abas a { padding: 12px 16px; text-decoration: none; color: #5c6b62; font-weight: 600; font-size: .95rem;
            border-bottom: 4px solid transparent; white-space: nowrap; }
  .abas a:hover, .abas a:focus-visible { color: #1d6b2b; outline: none; background: #f4f7f5; }
  .abas a.ativo { color: #1d6b2b; border-bottom-color: #2f9e41; }
  .pdfs { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; margin-top: 10px; }
  .pdfs a { color: #1d6b2b; background: #e9f6eb; padding: 6px 12px; border-radius: 999px;
            text-decoration: none; font-weight: 600; }
  .pdfs a:hover { background: #2f9e41; color: #fff; }
  @media (max-width: 480px) {
    .abas a { flex: 1; text-align: center; padding: 10px 4px; font-size: .8rem; white-space: normal; line-height: 1.25; }
  }
  @media print { .abas { display: none; } }
"""


def nav(ativa, prefixo="../"):
    links = "".join(
        f'<a href="{prefixo}{href}"{" class=\"ativo\" aria-current=\"page\"" if chave == ativa else ""}>{rotulo}</a>'
        for chave, href, rotulo in PAGINAS
    )
    return f'<nav class="abas" aria-label="Páginas do resultado"><div class="abas-in">{links}</div></nav>'


def links_pdf(prefixo="../"):
    return (f'<div class="pdfs"><a href="{prefixo}{PDF_FLORIANO}">📄 Lista oficial – Campus Floriano (PDF)</a>'
            f'<a href="{prefixo}{PDF_GERAL}">📄 Lista oficial – todos os campi (PDF)</a></div>')
