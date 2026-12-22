#!/usr/bin/env python3
"""Gera floriano/index.html (pódio por curso) a partir de dados/dados_floriano.json.

dados_floriano.json vem do PDF do Campus Floriano (pdftotext -layout + extrair_floriano.py).
Uso: python3 scripts/gerar_floriano.py
"""
import html
import json
from pathlib import Path

from comum import CSS_NAV, RAIZ, links_pdf, nav

dados = json.loads((RAIZ / "dados" / "dados_floriano.json").read_text(encoding="utf-8"))

MINUSC = {"de", "da", "das", "do", "dos", "e"}


def nome_fmt(n):
    ps = n.lower().split()
    return " ".join(p if (p in MINUSC and i > 0) else p.capitalize() for i, p in enumerate(ps))


def curso_fmt(c):
    # "TÉC. INTEGRADO AO MÉDIO - ADMINISTRAÇÃO / MANHÃ"
    modal, resto = c.split(" - ", 1)
    nome, turno = [s.strip() for s in resto.split("/")]
    nome = nome.replace("TÉCNICO EM ", "")
    modal = modal.replace("TÉC.", "Técnico").title().replace(" Ao ", " ao ").replace(" Ou ", " ou ")
    return nome.title().replace(" De ", " de "), modal, turno.capitalize()


def pts(v):
    return f"{v:.0f}" if v == int(v) else f"{v:.1f}".replace(".", ",")


ICONES = {
    "ADMINISTRAÇÃO": "📊", "EDIFICAÇÕES": "🏗️", "ELETROMECÂNICA": "⚙️",
    "INFORMÁTICA": "💻", "MEIO AMBIENTE": "🌱", "DESENVOLVIMENTO DE SISTEMAS": "🧑‍💻",
}


def icone(curso):
    for k, v in ICONES.items():
        if k in curso:
            return v
    return "🎓"


def degrau(c, lugar):
    e = html.escape
    return f"""
        <div class="degrau l{lugar}">
          <div class="cand">
            <div class="medalha" aria-hidden="true">{lugar}º</div>
            <div class="nome">{e(nome_fmt(c['nome']))}</div>
            <div class="parciais">Port. {pts(c['port'])} · Mat. {pts(c['mat'])}</div>
          </div>
          <div class="bloco">
            <span class="total">{pts(c['total'])}</span><span class="un">pontos</span>
          </div>
        </div>"""


secoes, chips = [], []
total_aprov = 0
for curso in dados:
    cand = curso["cand"]
    total_aprov += len(cand)
    nome, modal, turno = curso_fmt(curso["curso"])
    cid = f"curso-{curso['codigo']}"
    chips.append(f'<a class="chip" href="#{cid}">{icone(curso["curso"])} {html.escape(nome)}</a>')
    top = cand[:3]
    ultimos = cand[-3:]
    podio = degrau(top[1], 2) + degrau(top[0], 1) + degrau(top[2], 3)
    linhas_ult = "".join(
        f'<li><span class="pos">{c["ordem"]}º</span><span class="barra" style="--p:{c["total"] / top[0]["total"] * 100:.1f}%"></span>'
        f'<span class="pt">{pts(c["total"])} <small>pts</small></span></li>'
        for c in ultimos
    )
    secoes.append(f"""
    <section class="curso" id="{cid}">
      <header class="curso-cab">
        <span class="ic" aria-hidden="true">{icone(curso["curso"])}</span>
        <div>
          <h2>{html.escape(nome)}</h2>
          <p>{html.escape(modal)} · {html.escape(turno)} · {len(cand)} aprovados</p>
        </div>
      </header>
      <div class="podio" role="list" aria-label="Três melhores colocados em {html.escape(nome)}">{podio}
      </div>
      <div class="ultimos">
        <h3>Pontuação das 3 últimas colocações</h3>
        <ul>{linhas_ult}</ul>
        <p class="corte">Menor pontuação aprovada: <strong>{pts(ultimos[-1]["total"])} pontos</strong></p>
      </div>
    </section>""")

pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Melhores de Floriano – Resultado Exame Classificatório 2027.1 – IFPI</title>
<style>
  :root {{
    --verde: #2f9e41; --verde-esc: #1d6b2b; --verde-claro: #e9f6eb;
    --vermelho: #cd191e; --tinta: #1f2a24; --suave: #5c6b62; --fundo: #f4f7f5;
    --ouro: #e0a800; --prata: #9aa7b0; --bronze: #c07a3c;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", Roboto, "Open Sans", system-ui, sans-serif;
         color: var(--tinta); background: var(--fundo); line-height: 1.4; }}
  .topo {{ background: #fff; border-bottom: 6px solid var(--verde); }}
  .topo-in {{ max-width: 1200px; margin: 0 auto; padding: 18px 20px;
             display: flex; align-items: center; gap: 24px; flex-wrap: wrap; }}
  .topo img {{ height: 64px; width: auto; }}
  .titulo {{ flex: 1 1 320px; }}
  .titulo h1 {{ margin: 0; font-size: clamp(1.4rem, 3.2vw, 2.2rem); color: var(--verde-esc); }}
  .titulo p {{ margin: 4px 0 0; color: var(--suave); }}
  .resumo {{ background: var(--verde); color: #fff; }}
  .resumo-in {{ max-width: 1200px; margin: 0 auto; padding: 12px 20px;
               display: flex; gap: 10px; flex-wrap: wrap; justify-content: center; }}
  .chip {{ color: #fff; text-decoration: none; background: rgba(255,255,255,.15);
          border: 1px solid rgba(255,255,255,.35); padding: 6px 12px; border-radius: 999px;
          font-size: .9rem; white-space: nowrap; }}
  .chip:hover, .chip:focus-visible {{ background: #fff; color: var(--verde-esc); outline: none; }}
  main {{ max-width: 1200px; margin: 0 auto; padding: 24px 16px 40px;
         display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 520px), 1fr)); gap: 24px; }}
  .curso {{ background: #fff; border-radius: 16px; box-shadow: 0 2px 10px rgba(0,0,0,.06);
           padding: 20px; scroll-margin-top: 12px; display: flex; flex-direction: column; }}
  .curso-cab {{ display: flex; gap: 12px; align-items: center; margin-bottom: 8px; }}
  .curso-cab .ic {{ font-size: 2rem; width: 52px; height: 52px; display: grid; place-items: center;
                   background: var(--verde-claro); border-radius: 12px; flex: none; }}
  .curso-cab h2 {{ margin: 0; font-size: 1.3rem; color: var(--verde-esc); }}
  .curso-cab p {{ margin: 2px 0 0; color: var(--suave); font-size: .88rem; }}

  .podio {{ display: grid; grid-template-columns: repeat(3, 1fr); align-items: end; gap: 8px;
           margin-top: 12px; }}
  .degrau {{ display: flex; flex-direction: column; align-items: stretch; text-align: center; }}
  .cand {{ padding: 0 4px 10px; }}
  .medalha {{ width: 46px; height: 46px; margin: 0 auto 8px; border-radius: 50%; display: grid;
             place-items: center; font-weight: 800; color: #fff; font-size: 1rem;
             box-shadow: inset 0 -3px 0 rgba(0,0,0,.18), 0 2px 6px rgba(0,0,0,.15); }}
  .l1 .medalha {{ background: var(--ouro); width: 56px; height: 56px; font-size: 1.2rem; }}
  .l2 .medalha {{ background: var(--prata); }}
  .l3 .medalha {{ background: var(--bronze); }}
  .nome {{ font-weight: 700; font-size: .95rem; overflow-wrap: anywhere; }}
  .l1 .nome {{ font-size: 1.05rem; }}
  .parciais {{ color: var(--suave); font-size: .78rem; margin-top: 2px; }}
  .bloco {{ border-radius: 10px 10px 0 0; color: #fff; display: flex; flex-direction: column;
           justify-content: flex-start; align-items: center; padding-top: 12px; }}
  .l1 .bloco {{ height: 150px; background: linear-gradient(180deg, var(--verde), var(--verde-esc)); }}
  .l2 .bloco {{ height: 110px; background: linear-gradient(180deg, #45b057, var(--verde)); }}
  .l3 .bloco {{ height: 80px;  background: linear-gradient(180deg, #5cbf6d, #3fa450); }}
  .total {{ font-size: 2rem; font-weight: 800; line-height: 1; }}
  .l1 .total {{ font-size: 2.6rem; }}
  .un {{ font-size: .75rem; opacity: .9; text-transform: uppercase; letter-spacing: .05em; }}
  .podio + .ultimos {{ border-top: 4px solid var(--verde-esc); }}

  .ultimos {{ margin-top: 0; padding-top: 16px; }}
  .ultimos h3 {{ margin: 0 0 10px; font-size: .95rem; color: var(--suave); font-weight: 600; }}
  .ultimos ul {{ list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }}
  .ultimos li {{ display: grid; grid-template-columns: 44px 1fr 72px; align-items: center; gap: 10px; }}
  .pos {{ font-weight: 700; color: var(--suave); text-align: right; }}
  .barra {{ height: 12px; border-radius: 6px; background: #e7ece9; position: relative; overflow: hidden; }}
  .barra::after {{ content: ""; position: absolute; inset: 0 auto 0 0; width: var(--p);
                  background: #9fb5a6; border-radius: 6px; }}
  .pt {{ font-weight: 700; text-align: right; }}
  .pt small {{ font-weight: 400; color: var(--suave); }}
  .corte {{ margin: 12px 0 0; font-size: .88rem; color: var(--suave); }}
  .corte strong {{ color: var(--vermelho); }}

  footer {{ text-align: center; color: var(--suave); font-size: .82rem; padding: 0 16px 32px; }}

  @media (max-width: 480px) {{
    .topo img {{ height: 48px; }}
    .curso {{ padding: 16px 12px; }}
    .nome {{ font-size: .8rem; }} .l1 .nome {{ font-size: .88rem; }}
    .parciais {{ font-size: .7rem; }}
    .total {{ font-size: 1.5rem; }} .l1 .total {{ font-size: 1.9rem; }}
    .l1 .bloco {{ height: 120px; }} .l2 .bloco {{ height: 88px; }} .l3 .bloco {{ height: 64px; }}
    .medalha {{ width: 38px; height: 38px; }} .l1 .medalha {{ width: 46px; height: 46px; }}
  }}
{CSS_NAV}
  @media print {{
    .resumo {{ display: none; }} body {{ background: #fff; }}
    .curso {{ box-shadow: none; border: 1px solid #ccc; break-inside: avoid; }}
  }}
</style>
</head>
<body>
  <header class="topo">
    <div class="topo-in">
      <img src="../assets/Logo-IFPI-Floriano-Horizontal.png" alt="Instituto Federal do Piauí – Campus Floriano">
      <div class="titulo">
        <h1>Resultado Exame Classificatório 2027.1</h1>
        <p>Os 3 primeiros colocados de cada curso · {len(dados)} cursos · {total_aprov} aprovados</p>
      </div>
    </div>
  </header>
  {nav("floriano")}
  <nav class="resumo" aria-label="Cursos">
    <div class="resumo-in">{''.join(chips)}</div>
  </nav>
  <main>{''.join(secoes)}
  </main>
  <footer>
    Fonte: Lista de aprovados do Exame Classificatório 2027.1 – IFPI Campus Floriano (Comissão Organizadora, 22/12/2026).<br>
    Pontuação total = Língua Portuguesa + Matemática. Ordem conforme a classificação oficial.
    <br>Veja também o <a href="../piaui/">comparativo com os outros campi do Piauí</a>.
    {links_pdf()}
  </footer>
</body>
</html>
"""
(RAIZ / "floriano" / "index.html").write_text(pagina, encoding="utf-8")
print("index.html gerado:", total_aprov, "aprovados em", len(dados), "cursos")
