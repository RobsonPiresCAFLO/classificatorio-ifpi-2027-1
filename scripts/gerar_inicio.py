#!/usr/bin/env python3
"""Gera index.html (página inicial) unindo os dois resultados:
Melhores de Floriano (floriano/) e Comparativo Piauí (piaui/).
Uso: python3 scripts/gerar_inicio.py
"""
import html
import json
import re

from comum import CSS_NAV, RAIZ, links_pdf, nav

e = html.escape
fl = json.loads((RAIZ / "dados" / "dados_floriano.json").read_text(encoding="utf-8"))
geral = json.loads((RAIZ / "dados" / "dados_geral.json").read_text(encoding="utf-8"))

MINUSC = {"de", "da", "das", "do", "dos", "e"}
ICONES = {"ADMINISTRAÇÃO": "📊", "EDIFICAÇÕES": "🏗️", "ELETROMECÂNICA": "⚙️",
          "INFORMÁTICA": "💻", "MEIO AMBIENTE": "🌱", "DESENVOLVIMENTO DE SISTEMAS": "🧑‍💻"}


def separa(curso):
    modal, resto = curso.split(" - ", 1)
    m = re.match(r"(.+?)\s*[-/]\s*((?:MANHÃ|TARDE|NOITE)(?:\s*/\s*(?:MANHÃ|TARDE|NOITE))?)$", resto)
    return modal, m.group(1).replace("TÉCNICO EM ", "")


def titulo(s):
    ps = s.lower().split()
    return " ".join(p if (p in MINUSC and i > 0) else p.capitalize() for i, p in enumerate(ps))


def pts(v):
    return f"{v:.0f}" if v == int(v) else f"{v:.1f}".replace(".", ",")


linhas = []
total_fl = 0
for c in fl:
    cand = c["cand"]
    total_fl += len(cand)
    chave = separa(c["curso"])
    nome = chave[1]
    # posição de Floriano pela nota do 1º lugar entre as ofertas do mesmo curso (empates dividem a posição)
    notas = [o["cand"][0]["total"] for o in geral if separa(o["curso"]) == chave]
    nota_fl = cand[0]["total"]
    pos = 1 + sum(1 for n in notas if n > nota_fl)
    empate = sum(1 for n in notas if n == nota_fl) > 1
    if len(notas) == 1:
        pos_txt = "<b>1º</b> <small>exclusivo</small>"
    else:
        pos_txt = f"<b>{pos}º</b> <small>de {len(notas)}{' · empate' if empate else ''}</small>"
    linhas.append(f"""
        <tr>
          <td class="curso"><span aria-hidden="true">{ICONES.get(nome, "🎓")}</span> {e(titulo(nome))}</td>
          <td><strong>{e(titulo(cand[0]["nome"]))}</strong><small>{pts(nota_fl)} pontos</small></td>
          <td class="num">{pts(cand[-1]["total"])}</td>
          <td class="num">{pos_txt}</td>
        </tr>""")

chaves_fl = {separa(c["curso"]) for c in fl}
n_campi = len({o["campus"] for o in geral if separa(o["curso"]) in chaves_fl})

pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Resultado Exame Classificatório 2027.1 – IFPI Campus Floriano</title>
<meta name="description" content="Resultado do Exame Classificatório 2027.1 do IFPI Campus Floriano: pódio dos melhores de cada curso e comparativo com os outros campi do Piauí.">
<style>
  :root {{ --verde: #2f9e41; --verde-esc: #1d6b2b; --verde-claro: #e9f6eb; --vermelho: #cd191e;
          --tinta: #1f2a24; --suave: #5c6b62; --fundo: #f4f7f5; --linha: #e3e9e5; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", Roboto, "Open Sans", system-ui, sans-serif;
         color: var(--tinta); background: var(--fundo); line-height: 1.45; }}
  .topo {{ background: #fff; border-bottom: 6px solid var(--verde); }}
  .topo-in {{ max-width: 1200px; margin: 0 auto; padding: 18px 20px; display: flex; align-items: center;
             gap: 24px; flex-wrap: wrap; }}
  .topo img {{ height: 64px; width: auto; }}
  .titulo {{ flex: 1 1 320px; }}
  .titulo h1 {{ margin: 0; font-size: clamp(1.4rem, 3.2vw, 2.2rem); color: var(--verde-esc); }}
  .titulo p {{ margin: 4px 0 0; color: var(--suave); }}
  main {{ max-width: 1100px; margin: 0 auto; padding: 28px 16px 40px; display: grid; gap: 28px; }}
  .portas {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap: 20px; }}
  .porta {{ display: flex; flex-direction: column; gap: 8px; text-decoration: none; color: #fff; border-radius: 18px;
           padding: 26px; min-height: 210px; box-shadow: 0 6px 20px rgba(0,0,0,.12);
           transition: transform .15s, box-shadow .15s; }}
  .porta:hover, .porta:focus-visible {{ transform: translateY(-3px); box-shadow: 0 10px 28px rgba(0,0,0,.18); outline: none; }}
  .porta.fl {{ background: linear-gradient(145deg, #3fb052, var(--verde-esc)); }}
  .porta.pi {{ background: linear-gradient(145deg, #2a7d39, #134a1d); }}
  .porta .ic {{ font-size: 2.4rem; }}
  .porta h2 {{ margin: 0; font-size: 1.6rem; }}
  .porta p {{ margin: 0; opacity: .92; }}
  .porta .ir {{ margin-top: auto; font-weight: 700; }}
  .bloco {{ background: #fff; border-radius: 16px; padding: 22px; box-shadow: 0 2px 10px rgba(0,0,0,.06); }}
  .bloco h2 {{ margin: 0 0 4px; color: var(--verde-esc); font-size: 1.3rem; }}
  .bloco > p {{ margin: 0 0 14px; color: var(--suave); font-size: .92rem; }}
  .tabela {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; min-width: 560px; }}
  th {{ text-align: left; font-size: .75rem; text-transform: uppercase; letter-spacing: .04em; color: var(--suave);
       padding: 8px 10px; border-bottom: 2px solid var(--linha); }}
  td {{ padding: 12px 10px; border-bottom: 1px solid var(--linha); vertical-align: middle; }}
  td small {{ display: block; color: var(--suave); font-size: .8rem; }}
  td.curso {{ font-weight: 700; white-space: nowrap; }}
  td.num, th.num {{ text-align: center; }}
  td.num b {{ font-size: 1.3rem; color: var(--verde-esc); }}
  td.num small {{ display: inline; }}
  tbody tr:hover {{ background: var(--verde-claro); }}
  .numeros {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 16px; }}
  .numeros div {{ background: var(--verde-claro); border-radius: 12px; padding: 12px 14px; }}
  .numeros b {{ display: block; font-size: 1.8rem; color: var(--verde-esc); line-height: 1.1; }}
  .numeros span {{ font-size: .85rem; color: var(--suave); }}
  main > * {{ min-width: 0; }}
  @media (max-width: 640px) {{
    table {{ min-width: 0; }}
    thead {{ display: none; }}
    tr {{ display: grid; grid-template-columns: 1fr auto; gap: 4px 12px; padding: 12px 4px;
          border-bottom: 1px solid var(--linha); }}
    td {{ padding: 0; border: 0; }}
    td.curso {{ grid-column: 1 / -1; font-size: 1.05rem; color: var(--verde-esc); }}
    td.num {{ text-align: left; }}
    td.num:nth-child(3)::before {{ content: "Menor nota aprovada: "; color: var(--suave); font-size: .85rem; }}
    td.num:nth-child(4) {{ grid-column: 2; grid-row: 2 / span 2; align-self: center; text-align: right; }}
    td.num:nth-child(4) small {{ display: block; }}
    .porta {{ min-height: 0; padding: 20px; }}
  }}
  footer {{ text-align: center; color: var(--suave); font-size: .82rem; padding: 0 16px 32px; }}
  footer a {{ color: var(--verde-esc); }}
{CSS_NAV}
</style>
</head>
<body>
  <header class="topo">
    <div class="topo-in">
      <img src="assets/Logo-IFPI-Floriano-Horizontal.png" alt="Instituto Federal do Piauí – Campus Floriano">
      <div class="titulo">
        <h1>Resultado Exame Classificatório 2027.1</h1>
        <p>IFPI Campus Floriano · os melhores de cada curso e o comparativo com os campi do Piauí</p>
      </div>
    </div>
  </header>
  {nav("inicio", prefixo="./")}
  <main>
    <section class="portas" aria-label="Resultados">
      <a class="porta fl" href="floriano/">
        <span class="ic" aria-hidden="true">🏆</span>
        <h2>Melhores de Floriano</h2>
        <p>Pódio com os 3 primeiros colocados de cada um dos {len(fl)} cursos do Campus Floriano e a pontuação das 3 últimas colocações.</p>
        <span class="ir">Ver o pódio →</span>
      </a>
      <a class="porta pi" href="piaui/">
        <span class="ic" aria-hidden="true">📍</span>
        <h2>Comparativo Piauí</h2>
        <p>Ranking da nota do 1º lugar entre os campi do IFPI que ofertam os mesmos cursos de Floriano, com a pontuação dos 3 últimos aprovados.</p>
        <span class="ir">Ver o comparativo →</span>
      </a>
    </section>

    <section class="bloco">
      <h2>Floriano em números</h2>
      <p>Resumo dos dois resultados para cada curso do campus.</p>
      <div class="numeros">
        <div><b>{len(fl)}</b><span>cursos em Floriano</span></div>
        <div><b>{total_fl}</b><span>aprovados em Floriano</span></div>
        <div><b>{n_campi}</b><span>campi do IFPI no comparativo</span></div>
      </div>
      <div class="tabela">
        <table>
          <thead><tr><th>Curso</th><th>1º lugar em Floriano</th><th class="num">Menor nota aprovada</th><th class="num">Posição no Piauí*</th></tr></thead>
          <tbody>{''.join(linhas)}
          </tbody>
        </table>
      </div>
      <p style="margin:10px 0 0;font-size:.8rem;color:var(--suave)">* Posição da nota do 1º colocado de Floriano entre as ofertas do mesmo curso no IFPI (notas iguais dividem a posição).</p>
    </section>
  </main>
  <footer>
    Fonte: listas oficiais de aprovados do Exame Classificatório 2027.1 – IFPI (Comissão Organizadora, 22/12/2026).
    {links_pdf(prefixo="")}
  </footer>
</body>
</html>
"""
(RAIZ / "index.html").write_text(pagina, encoding="utf-8")
print("index.html (início) gerado")
