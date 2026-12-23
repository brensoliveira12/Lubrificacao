# Gera o index.html do app a partir da planilha de conferência (só linhas com Status = Conferido).
# Uso: python3 tools/build_app.py planilha.xlsx URL_DO_APP [prefixo_tag]
import openpyxl,json,re,sys,html,segno
src,url=sys.argv[1],sys.argv[2];pref=sys.argv[3] if len(sys.argv)>3 else 'PB1.'
wb=openpyxl.load_workbook(src,data_only=True)
EQI={r[0]:r for r in wb['Equipamentos'].iter_rows(min_row=2,values_only=True) if r[0]}
# Linha/área de equipamentos que não estão na aba Equipamentos: copiadas de outro equipamento da mesma área/linha.
def tinfo(t):
  p=t.split('.');lin=are=''
  for k,v in EQI.items():
    q=k.split('.')
    if q[:3]==p[:3]: lin,are=v[2],v[3];break
    if q[:2]==p[:2] and not lin: lin=v[2]
  return (t,'',lin,are,'–')
NI={str(r[0]).strip():r[1] for r in wb['Lubrificantes'].iter_rows(min_row=2,values_only=True) if r[0]}
def sc(t):
  t=re.sub(r'\s+',' ',str(t or '')).strip()
  if t.isupper() or t==t.upper():
    t=t.capitalize()
    KEEP={'MDF','ID','HP','LA','LOA','UH','SKF','EP','EP2','NLGI','ISO','VG','CLP','PG','TB','CV','ACIO','SAF'}
    t=' '.join(w.upper() if (w.strip('()-,.').upper() in KEEP or any(ch.isdigit() for ch in w)) else w for w in t.split(' '))
  return t
def slug(t): return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-')
def niv(v):
  v=str(v or '').strip()
  return '' if v in ('','0','None') else v.replace('.0','')
eqs={}
for r in wb['Pontos'].iter_rows(min_row=2,values_only=True):
  if not r[1] or not str(r[1]).startswith(pref) or (r[14] or '').strip()!='Conferido': continue
  et=r[1].strip();info=EQI.get(et) or tinfo(et)
  e=eqs.setdefault(et,dict(h=slug(et),tag=et,nome=sc(info[1] or r[2]),linha=sc(info[2]),area=sc(info[3]),abc=info[4] or 'S',subs={}))
  st=(r[3] or et).strip();sn=sc(r[4]) if r[3] and r[3].strip()!=et else 'Pontos do próprio equipamento'
  d=e['subs'].setdefault(st,dict(tag=st,nome=sn,pts=[]))
  lub=str(r[8]).strip() if r[8] else ''
  ni=niv(r[9]) or niv(NI.get(lub))
  n=r[7] if isinstance(r[7],(int,float)) and r[7] else None
  d['pts'].append(dict(p=sc(str(r[5] or '').strip(' –-')),d=sc(r[6]) if r[6] else '',n=int(n) if n else None,lub=lub,ni=ni,q=str(r[10]).strip() if r[10] else '',t=[[str(r[11] or 'Não informada'),str(r[12] or 'Lubrificar')]],obs=sc(r[15]) if r[15] else ''))
EQ=[]
for et in sorted(eqs):
  e=eqs[et];subs=sorted(e['subs'].values(),key=lambda d:(d['tag']!=et,d['tag']));e['subs']=subs;EQ.append(e)
if not EQ: sys.exit('ERRO: nenhuma linha com Status "Conferido" encontrada na planilha. O app não foi alterado.')
s=open(__import__('os').environ.get('TEMPLATE',__import__('os').path.join(__import__('os').path.dirname(__file__),'template.html'))).read().replace('/*DATA*/[]',json.dumps(EQ,ensure_ascii=False).replace('</','<\\/'))
def lab(h,title,tag,cls=''):
  svg=segno.make(url+'#'+h,error='m').svg_inline(scale=5,dark='#101418',light='#ffffff',border=2)
  return f'<figure class="lab {cls}"><div class="qr">{svg}</div><figcaption><b>{html.escape(title)}</b><span>{html.escape(tag)}</span><small>Aponte a câmera do celular</small></figcaption></figure>'
out=''
for e in EQ:
  out+=f'<h2 class="grp">{html.escape(e["nome"])}</h2><div class="labs">'+lab(e['h'],e['nome']+' (todos os locais)',e['tag'],'all')
  for d in e['subs']:
    k=slug(d['tag'])+('-local' if d['tag']==e['tag'] else '')
    out+=lab(k,d['nome'] if d['tag']!=e['tag'] else e['nome']+' – pontos do equipamento',d['tag'])
  out+='</div>'
PCSS="""@page{size:A4;margin:10mm}*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;color:#101418}
.sheet{display:grid;grid-template-columns:90mm 90mm;grid-auto-rows:131mm;gap:6mm 8mm;justify-content:center}
.pl{border:1.2mm solid #101418;border-radius:4mm;overflow:hidden;display:flex;flex-direction:column;align-items:center;break-inside:avoid;page-break-inside:avoid;background:#fff}
.pl.all{border-color:#c62828}.hd{width:100%;background:#ffd84a;text-align:center;font-weight:800;font-size:14pt;letter-spacing:.5px;padding:3mm 0}.pl.all .hd{background:#101418;color:#ffd84a}
.pl svg{width:62mm;height:62mm;margin:5mm 0 3mm}figcaption{text-align:center;padding:0 5mm;display:flex;flex-direction:column;gap:1.5mm}figcaption b{font-size:13pt;line-height:1.15}figcaption span{font-weight:700;font-size:11pt}
.ft{margin-top:auto;width:100%;text-align:center;font-size:9pt;color:#5a6470;border-top:.3mm solid #ccc;padding:2mm 0}
@media screen{body{background:#eee;padding:10mm}}"""
page=s.replace('<!--QR-->',out).replace('/*PRINTCSS*/""',json.dumps(PCSS))
open(__import__('os').environ.get('OUT','index.html'),'w').write(page)
# print version for PDF
items=''
for m in re.finditer(r'<figure class="lab ?(all)?[^"]*"><div class="qr">(.*?)</div>(<figcaption>.*?</figcaption>)</figure>',out,re.S):
  cap=re.sub(r'<small>.*?</small>','',m.group(3))
  items+=f'<div class="pl {m.group(1) or ""}"><div class="hd">LUBRIFICAÇÃO</div>{m.group(2)}{cap}<div class="ft">Aponte a câmera do celular</div></div>'
open(__import__('os').environ.get('PRINT_OUT','/tmp/etiquetas_print.html'),'w').write(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>{PCSS}</style></head><body><div class="sheet">{items}</div></body></html>')
print(len(EQ),[(e['tag'],len(e['subs']),sum(len(d['pts']) for d in e['subs'])) for e in EQ])
