"""Extrai todas as ofertas (campus/curso/turno) do PDF geral (pdftotext -layout).
Uso: python3 scripts/extrair_geral.py geral.txt dados/dados_geral.json"""
import re, json, sys
txt = open(sys.argv[1], encoding="utf-8").read()
ofertas = {}; cod = curso = None; cur = None
row = re.compile(r'^(\d{6})\s+(.+?)\s{2,}(\d\d/\d\d/\d{4})\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(\d+)\s*º\s+(\S+)\s+(\S+)\s+(APROVADO.*)$')
for l in txt.splitlines():
    m = re.match(r'\s*CÓDIGO:\s+(\d+)', l)
    if m: cod = m.group(1); continue
    m = re.match(r'\s*CURSO\s+(.+?)\s{2,}CA =', l)
    if m: curso = m.group(1).strip(); continue
    m = re.match(r'\s*CAMPUS:\s+(.+?)\s*$', l)
    if m:
        campus = m.group(1).strip()
        # só cria oferta logo após CÓDIGO/CURSO (ignora a seção 'demanda insuficiente', que não tem notas)
        cur = ofertas.setdefault((campus, cod, curso), {'campus': campus, 'codigo': cod, 'curso': curso, 'cand': []}) if cod else None
        cod = None
        continue
    m = row.match(l.strip())
    if m and cur is not None:
        cur['cand'].append(dict(nome=m[2].strip(), port=float(m[4]), mat=float(m[5]), total=float(m[6]), ordem=int(m[7])))
ofertas = {k: o for k, o in ofertas.items() if o['cand']}
n = 0
for o in ofertas.values():
    o['cand'].sort(key=lambda x: x['ordem']); n += len(o['cand'])
    if [x['ordem'] for x in o['cand']] != list(range(1, len(o['cand']) + 1)):
        print('ORDEM QUEBRADA:', o['campus'], o['curso'], [x['ordem'] for x in o['cand']], file=sys.stderr)
print(len(ofertas), 'ofertas,', n, 'candidatos', file=sys.stderr)
json.dump(list(ofertas.values()), open(sys.argv[2], 'w', encoding="utf-8"), ensure_ascii=False, indent=1)
