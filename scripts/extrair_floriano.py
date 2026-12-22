"""Extrai os aprovados do PDF do Campus Floriano (pdftotext -layout).
Uso: python3 scripts/extrair_floriano.py floriano.txt dados/dados_floriano.json"""
import re, json, sys
txt=open(sys.argv[1]).read()
cursos={}; cur=None
row=re.compile(r'^(\d{6})\s+(.+?)\s{2,}(\d\d/\d\d/\d{4})\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(\d+)\s*º\s+(\S+)\s+(\S+)\s+(APROVADO.*)$')
for l in txt.splitlines():
    m=re.match(r'\s*CÓDIGO:\s+(\d+)',l)
    if m: cod=m.group(1); continue
    m=re.match(r'\s*CURSO\s+(.+?)\s{2,}CA =',l)
    if m:
        cur=cursos.setdefault(cod,{'codigo':cod,'curso':m.group(1).strip(),'cand':[]}); continue
    m=row.match(l.strip())
    if m:
        cur['cand'].append(dict(insc=m[1],nome=m[2].strip(),port=float(m[4]),mat=float(m[5]),total=float(m[6]),ordem=int(m[7]),sc=m[8],ca=m[9],sit=m[10].strip()))
for c in cursos.values():
    c['cand'].sort(key=lambda x:x['ordem'])
    print(c['codigo'],c['curso'],len(c['cand']),[x['ordem'] for x in c['cand']]==list(range(1,len(c['cand'])+1)), file=sys.stderr)
json.dump(list(cursos.values()),open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
