#!/usr/bin/env python3
"""Gera piaui/index.html: ranking da nota do 1º colocado entre os campi que oferecem
os mesmos cursos do Campus Floriano + pontuação dos 3 últimos aprovados.

Fluxo:
  pdftotext -layout "lista_de_aprovados_classificatório_2027.1_2026-12-22.pdf" geral.txt
  python3 scripts/extrair_geral.py geral.txt dados/dados_geral.json
  python3 scripts/gerar_piaui.py
"""
import html
import json
import re
from pathlib import Path

from comum import CSS_NAV, RAIZ, links_pdf, nav

dados = json.loads((RAIZ / "dados" / "dados_geral.json").read_text(encoding="utf-8"))
NOTA_MAX = 60  # Português (30) + Matemática (30)
CAMPUS_DESTAQUE = "FLORIANO"

# Ofertas sem prova (seção "Cursos com demanda insuficiente" do PDF): todos os inscritos aprovados, sem nota.
SEM_PROVA = [
    ("BARRAS", "TÉC. INTEGRADO AO MÉDIO - MEIO AMBIENTE / MANHÃ"),
    ("ESPERANTINA", "TÉC. INTEGRADO AO MÉDIO - MEIO AMBIENTE / MANHÃ"),
    ("VALENÇA", "TÉC. INTEGRADO AO MÉDIO - MEIO AMBIENTE - MANHÃ / TARDE"),
    ("CAMPUS PIO IX", "TÉC. INTEGRADO AO MÉDIO - INFORMÁTICA / TARDE"),
    ("OEIRAS", "TÉC. INTEGRADO AO MÉDIO - INFORMÁTICA / TARDE"),
    ("URUÇUÍ", "TÉC. INTEGRADO AO MÉDIO - INFORMÁTICA / MANHÃ"),
    ("PICOS", "CONCOMITANTE OU SUBSEQUENTE - TÉCNICO EM DESENVOLVIMENTO DE SISTEMAS / NOITE"),
]

MINUSC = {"de", "da", "das", "do", "dos", "e"}
ICONES = {"ADMINISTRAÇÃO": "📊", "EDIFICAÇÕES": "🏗️", "ELETROMECÂNICA": "⚙️",
          "INFORMÁTICA": "💻", "MEIO AMBIENTE": "🌱", "DESENVOLVIMENTO DE SISTEMAS": "🧑‍💻"}


def separa(curso):
    """'TÉC. INTEGRADO AO MÉDIO - ADMINISTRAÇÃO / MANHÃ' -> (modalidade, nome, turno)"""
    modal, resto = curso.split(" - ", 1)
    m = re.match(r"(.+?)\s*[-/]\s*((?:MANHÃ|TARDE|NOITE)(?:\s*/\s*(?:MANHÃ|TARDE|NOITE))?)$", resto)
    return modal, m.group(1).replace("TÉCNICO EM ", ""), m.group(2)


def titulo(s):
    ps = s.lower().replace(" - ", " ").split()
    out = " ".join(p if (p in MINUSC and i > 0) else p.capitalize() for i, p in enumerate(ps))
    return re.sub(r"\b(Ii|Iii|Iv|Ix)\b", lambda m: m.group(1).upper(), out)


def campus_fmt(c):
    return titulo(c.replace("CAMPUS ", ""))


def turno_fmt(t):
    return " e ".join(x.strip().capitalize() for x in t.split("/"))


def modal_fmt(m):
    return m.replace("TÉC.", "Técnico").title().replace(" Ao ", " ao ").replace(" Ou ", " ou ")


def pts(v):
    return f"{v:.0f}" if v == int(v) else f"{v:.1f}".replace(".", ",")


e = html.escape

# Cursos ofertados em Floriano (modalidade + nome, sem turno)
cursos_fl = []
for o in dados:
    if o["campus"] == CAMPUS_DESTAQUE:
        modal, nome, _ = separa(o["curso"])
        if (modal, nome) not in cursos_fl:
            cursos_fl.append((modal, nome))

secoes, chips, resumo = [], [], []
for modal, nome in cursos_fl:
    ofertas = []
    for o in dados:
        m2, n2, turno = separa(o["curso"])
        if (m2, n2) == (modal, nome):
            ofertas.append(dict(campus=o["campus"], turno=turno, n=len(o["cand"]),
                                primeiro=o["cand"][0], ultimos=o["cand"][-3:]))
    # ranking pela nota do 1º lugar (empates dividem a posição; desempate visual pelo nome do campus)
    ofertas.sort(key=lambda x: (-x["primeiro"]["total"], x["campus"]))
    pos_ant, nota_ant = 0, None
    for i, o in enumerate(ofertas, 1):
        if o["primeiro"]["total"] != nota_ant:
            pos_ant, nota_ant = i, o["primeiro"]["total"]
        o["pos"] = pos_ant
    empates = {}
    for o in ofertas:
        empates[o["pos"]] = empates.get(o["pos"], 0) + 1

    nome_fmt = titulo(nome)
    cid = "c-" + re.sub(r"[^a-z]+", "-", nome.lower().encode("ascii", "ignore").decode())
    ic = ICONES.get(nome, "🎓")
    chips.append(f'<a class="chip" href="#{cid}">{ic} {e(nome_fmt)}</a>')

    fl = next(o for o in ofertas if o["campus"] == CAMPUS_DESTAQUE)
    total = len(ofertas)
    pos_txt = f'{fl["pos"]}º' + ('<small>empate</small>' if empates[fl["pos"]] > 1 else "")
    resumo.append(f"""
      <a class="kpi" href="#{cid}">
        <span class="kpi-ic" aria-hidden="true">{ic}</span>
        <span class="kpi-nome">{e(nome_fmt)}</span>
        <span class="kpi-pos">{pos_txt if total > 1 else '1º<small>exclusivo</small>'}</span>
        <span class="kpi-sub">{f"entre {total} ofertas" if total > 1 else "só Floriano oferta"} · 1º lugar com {pts(fl["primeiro"]["total"])} pts</span>
      </a>""")

    linhas = []
    for o in ofertas:
        p = o["primeiro"]
        dest = " destaque" if o["campus"] == CAMPUS_DESTAQUE else ""
        med = {1: "ouro", 2: "prata", 3: "bronze"}.get(o["pos"], "")
        ult = "".join(f'<span class="u">{pts(c["total"])}</span>' for c in o["ultimos"])
        ult_pos = f'{o["ultimos"][0]["ordem"]}º ao {o["ultimos"][-1]["ordem"]}º'
        linhas.append(f"""
        <li class="linha{dest}">
          <span class="pos {med}">{o["pos"]}º</span>
          <span class="campus"><strong>{e(campus_fmt(o["campus"]))}</strong>
            <small>{e(turno_fmt(o["turno"]))} · {o["n"]} aprovados</small></span>
          <span class="primeiro">
            <span class="barra" style="--p:{p["total"] / NOTA_MAX * 100:.1f}%"><b>{pts(p["total"])}</b></span>
            <small>{e(titulo(p["nome"]))} · Port. {pts(p["port"])} · Mat. {pts(p["mat"])}</small>
          </span>
          <span class="ultimos" title="Pontuação do {ult_pos} colocado">{ult}<small>{ult_pos}</small></span>
        </li>""")

    sem = [c for c, cur in SEM_PROVA if separa(cur)[:2] == (modal, nome)]
    nota_sem = (f'<p class="nota">Sem prova (demanda insuficiente – todos os inscritos aprovados, sem nota): '
                f'{e(", ".join(campus_fmt(c) for c in sem))}.</p>') if sem else ""
    exclusivo = ('<p class="nota">Curso ofertado apenas pelo Campus Floriano neste exame.</p>'
                 if total == 1 else "")

    secoes.append(f"""
    <section class="curso" id="{cid}">
      <header class="curso-cab">
        <span class="ic" aria-hidden="true">{ic}</span>
        <div>
          <h2>{e(nome_fmt)}</h2>
          <p>{e(modal_fmt(modal))} · {total} {"oferta" if total == 1 else "ofertas comparadas"}</p>
        </div>
      </header>
      <div class="cab-tabela" aria-hidden="true">
        <span>Pos.</span><span>Campus</span><span>Pontuação do 1º lugar (de {NOTA_MAX})</span><span>3 últimos aprovados</span>
      </div>
      <ol class="ranking">{''.join(linhas)}
      </ol>{exclusivo}{nota_sem}
    </section>""")

pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Comparativo Piauí – Resultado Exame Classificatório 2027.1 – IFPI</title>
<style>
  :root {{
    --verde: #2f9e41; --verde-esc: #1d6b2b; --verde-claro: #e9f6eb;
    --vermelho: #cd191e; --tinta: #1f2a24; --suave: #5c6b62; --fundo: #f4f7f5; --linha: #e3e9e5;
    --ouro: #e0a800; --prata: #9aa7b0; --bronze: #c07a3c;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", Roboto, "Open Sans", system-ui, sans-serif;
         color: var(--tinta); background: var(--fundo); line-height: 1.4; }}
  .topo {{ background: #fff; border-bottom: 6px solid var(--verde); }}
  .topo-in {{ max-width: 1100px; margin: 0 auto; padding: 18px 20px; display: flex;
             align-items: center; gap: 24px; flex-wrap: wrap; }}
  .topo img {{ height: 64px; width: auto; }}
  .titulo {{ flex: 1 1 320px; }}
  .titulo h1 {{ margin: 0; font-size: clamp(1.4rem, 3.2vw, 2.2rem); color: var(--verde-esc); }}
  .titulo p {{ margin: 4px 0 0; color: var(--suave); }}
  .faixa {{ background: var(--verde); color: #fff; }}
  .faixa-in {{ max-width: 1100px; margin: 0 auto; padding: 12px 20px; display: flex; gap: 10px;
              flex-wrap: wrap; justify-content: center; }}
  .chip {{ color: #fff; text-decoration: none; background: rgba(255,255,255,.15);
          border: 1px solid rgba(255,255,255,.35); padding: 6px 12px; border-radius: 999px;
          font-size: .9rem; white-space: nowrap; }}
  .chip:hover, .chip:focus-visible {{ background: #fff; color: var(--verde-esc); outline: none; }}
  main {{ max-width: 1100px; margin: 0 auto; padding: 24px 16px 40px; display: grid; gap: 24px; }}

  .resumo h2 {{ margin: 0 0 4px; font-size: 1.2rem; color: var(--verde-esc); }}
  .resumo > p {{ margin: 0 0 14px; color: var(--suave); font-size: .92rem; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 165px), 1fr)); gap: 12px; }}
  .kpi {{ background: #fff; border-radius: 14px; padding: 14px; text-decoration: none; color: inherit;
         box-shadow: 0 2px 10px rgba(0,0,0,.06); display: grid; gap: 2px; border-top: 4px solid var(--verde); }}
  .kpi:hover {{ box-shadow: 0 4px 16px rgba(0,0,0,.12); }}
  .kpi-ic {{ font-size: 1.4rem; }}
  .kpi-nome {{ font-weight: 600; font-size: .9rem; }}
  .kpi-pos {{ font-size: 2rem; font-weight: 800; color: var(--verde-esc); line-height: 1.1; }}
  .kpi-pos small {{ font-size: .8rem; font-weight: 600; margin-left: 6px; color: var(--suave);
                   background: #eef2ef; padding: 2px 8px; border-radius: 999px; vertical-align: middle; }}
  .kpi-sub {{ font-size: .78rem; color: var(--suave); }}

  .curso {{ background: #fff; border-radius: 16px; box-shadow: 0 2px 10px rgba(0,0,0,.06);
           padding: 20px; scroll-margin-top: 12px; }}
  .curso-cab {{ display: flex; gap: 12px; align-items: center; margin-bottom: 14px; }}
  .curso-cab .ic {{ font-size: 2rem; width: 52px; height: 52px; display: grid; place-items: center;
                   background: var(--verde-claro); border-radius: 12px; flex: none; }}
  .curso-cab h2 {{ margin: 0; font-size: 1.3rem; color: var(--verde-esc); }}
  .curso-cab p {{ margin: 2px 0 0; color: var(--suave); font-size: .88rem; }}

  .cab-tabela, .linha {{ display: grid; grid-template-columns: 52px minmax(150px, 1.1fr) 2fr 170px;
                         gap: 14px; align-items: center; }}
  .cab-tabela {{ font-size: .75rem; text-transform: uppercase; letter-spacing: .04em; color: var(--suave);
                padding: 0 10px 8px; border-bottom: 2px solid var(--linha); }}
  .ranking {{ list-style: none; margin: 0; padding: 0; }}
  .linha {{ padding: 10px; border-bottom: 1px solid var(--linha); }}
  .linha.destaque {{ background: var(--verde-claro); border-radius: 10px; border: 2px solid var(--verde);
                    margin: 4px 0; }}
  .linha.destaque .campus strong::after {{ content: "★"; color: var(--verde); margin-left: 6px; }}
  .pos {{ width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; font-weight: 800;
         background: #eef2ef; color: var(--suave); }}
  .pos.ouro {{ background: var(--ouro); color: #fff; }}
  .pos.prata {{ background: var(--prata); color: #fff; }}
  .pos.bronze {{ background: var(--bronze); color: #fff; }}
  .campus {{ display: grid; }}
  .campus small, .primeiro small, .ultimos small {{ color: var(--suave); font-size: .76rem; }}
  .primeiro {{ display: grid; gap: 3px; min-width: 0; }}
  .barra {{ position: relative; height: 26px; background: #eef2ef; border-radius: 6px; overflow: hidden; }}
  .barra::before {{ content: ""; position: absolute; inset: 0 auto 0 0; width: var(--p);
                   background: linear-gradient(90deg, #5cbf6d, var(--verde)); border-radius: 6px; }}
  .destaque .barra::before {{ background: linear-gradient(90deg, var(--verde), var(--verde-esc)); }}
  .barra b {{ position: absolute; left: 8px; top: 50%; transform: translateY(-50%); color: #fff;
             font-size: .95rem; text-shadow: 0 1px 1px rgba(0,0,0,.25); }}
  .primeiro small {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .ultimos {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .ultimos .u {{ min-width: 38px; text-align: center; padding: 4px 6px; border-radius: 8px; font-weight: 700;
                background: #fbeaea; color: var(--vermelho); font-size: .92rem; }}
  .ultimos small {{ flex-basis: 100%; }}
  .nota {{ margin: 12px 0 0; font-size: .84rem; color: var(--suave); }}

  footer {{ text-align: center; color: var(--suave); font-size: .82rem; padding: 0 16px 32px; }}

  @media (max-width: 720px) {{
    .cab-tabela {{ display: none; }}
    .linha {{ grid-template-columns: 44px 1fr; grid-template-areas: "pos campus" "pos primeiro" "pos ultimos";
             row-gap: 6px; }}
    .pos {{ grid-area: pos; align-self: start; }}
    .campus {{ grid-area: campus; }} .primeiro {{ grid-area: primeiro; }} .ultimos {{ grid-area: ultimos; }}
    .ultimos small {{ flex-basis: auto; }}
    .ultimos::before {{ content: "3 últimos:"; font-size: .76rem; color: var(--suave); }}
    .primeiro small {{ white-space: normal; }}
    .topo img {{ height: 48px; }}
    .curso {{ padding: 16px 10px; }}
  }}
{CSS_NAV}
  @media print {{
    .faixa {{ display: none; }} body {{ background: #fff; }}
    .curso, .kpi {{ box-shadow: none; border: 1px solid #ccc; break-inside: avoid; }}
  }}
</style>
</head>
<body>
  <header class="topo">
    <div class="topo-in">
      <img src="../assets/Logo-IFPI-Floriano-Horizontal.png" alt="Instituto Federal do Piauí – Campus Floriano">
      <div class="titulo">
        <h1>Resultado Exame Classificatório 2027.1</h1>
        <p>Comparativo entre os campi do IFPI que ofertam os mesmos cursos do Campus Floriano</p>
      </div>
    </div>
  </header>
  {nav("piaui")}
  <nav class="faixa" aria-label="Cursos"><div class="faixa-in">{''.join(chips)}</div></nav>
  <main>
    <section class="resumo">
      <h2>Posição do Campus Floriano</h2>
      <p>Classificação pela pontuação do 1º colocado de cada curso, comparada com as demais ofertas do mesmo curso no IFPI.</p>
      <div class="kpis">{''.join(resumo)}
      </div>
    </section>{''.join(secoes)}
  </main>
  <footer>
    Fonte: Lista geral de aprovados do Exame Classificatório 2027.1 – IFPI (Comissão Organizadora, 22/12/2026).<br>
    Pontuação = Língua Portuguesa (30) + Matemática (30). Notas iguais dividem a mesma posição.
    Mesmo curso = mesmo nome e mesma modalidade, em qualquer turno.
    <br>Veja também o <a href="../floriano/">pódio dos melhores de cada curso de Floriano</a>.
    {links_pdf()}
  </footer>
</body>
</html>
"""
(RAIZ / "piaui" / "index.html").write_text(pagina, encoding="utf-8")
print("index.html gerado com", len(cursos_fl), "cursos")
