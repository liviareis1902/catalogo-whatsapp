import sys, csv, re, html, xml.etree.ElementTree as ET
src, out = sys.argv[1], sys.argv[2]
so = sys.argv[3] if len(sys.argv)>3 else ''  # 'L' = só locação, 'V' = só venda
root = ET.parse(src).getroot()
def g(e, t):
    x = e.find(t); return (x.text or '').strip() if x is not None and x.text else ''
def num(s):
    try: return float(s.replace(',', '.'))
    except: return 0.0
rows, skipped, seen = [], [], set()
for im in root.iter('imovel'):
    ref = g(im,'referencia'); trans = g(im,'transacao')
    if so and trans!=so: continue
    price = num(g(im,'valor') if trans=='V' else g(im,'valor_locacao'))
    fotos = [u.text.strip() for u in im.iter('url') if u.text]
    if price <= 0 or not fotos:
        skipped.append((ref, 'sem preço' if price<=0 else 'sem foto')); continue
    tipo, bairro, cidade = g(im,'tipo'), g(im,'bairro'), g(im,'cidade')
    acao = 'à venda' if trans=='V' else 'para alugar'
    title = f"{tipo} {acao} - {bairro}, {cidade}"
    q = g(im,'quartos')
    if q and q!='0': title += f" ({q} qts)"
    title = f"{title} | {ref}"[:150]
    d = html.unescape(g(im,'descritivo'))
    d = re.sub(r'<br\s*/?>', '\n', d, flags=re.I); d = re.sub(r'<[^>]+>', ' ', d)
    d = re.sub(r'#\w+', '', d)                       # remove hashtags
    d = re.sub(r'(\d,\d{2})\s*ms\b', r'\1/mês', d)   # "3.612,00ms" -> "/mês"
    d = re.sub(r'([a-zà-ÿ!.])([A-ZÀ-Ý][a-zà-ÿ])', r'\1\n\2', d)   # texto colado: "térreo!Com" -> quebra
    d = re.sub(r'[ \t]+', ' ', d)
    out_lines, blank = [], False
    for l in d.split('\n'):
        l = l.strip()
        if not l:
            blank = True; continue
        if re.match(r'- [^:]{3,60}:', l):
            l = '• ' + l[2:].rstrip(' ,')
            l = re.sub(r'\s*,\s*', ', ', l)
        both_bul = out_lines and l.startswith('• ') and out_lines[-1].startswith('• ')
        if out_lines and not both_bul and (blank or (l.startswith('• ') != out_lines[-1].startswith('• '))) and out_lines[-1] != '':
            out_lines.append('')
        out_lines.append(l); blank = False
    d = '\n'.join(out_lines).strip()
    def brl(v): return ('R$ ' + f"{v:,.2f}").replace(',','X').replace('.',',').replace('X','.')
    head = [f"Código: {ref}"]
    loc = ', '.join(x for x in [bairro, cidade] if x)
    if loc: head.append(f"Local: {loc}")
    head.append(('Aluguel: ' + brl(price) + '/mês') if trans=='L' else ('Valor: ' + brl(price)))
    a = g(im,'area_util'); a = a if a and a!='0' else g(im,'area_total')
    feats = []
    if a and a!='0': feats.append(f"{a} m²")
    q, su, b, v = g(im,'quartos'), g(im,'suites'), g(im,'banheiro'), g(im,'garagem')
    if q and q!='0': feats.append(f"{q} quarto{'s' if q!='1' else ''}" + (f" ({su} suíte{'s' if su!='1' else ''})" if su and su!='0' else ''))
    if b and b!='0': feats.append(f"{b} banheiro{'s' if b!='1' else ''}")
    if v and v!='0': feats.append(f"{v} vaga{'s' if v!='1' else ''}")
    if feats: head.append(' | '.join(feats))
    c=num(g(im,'valor_condominio')); i=num(g(im,'valor_iptu'))
    if c>0: head.append(f"Condomínio: {brl(c)}")
    if i>0: head.append(f"IPTU: {brl(i)}")
    desc = ('\n'.join(head) + '\n\n' + d)[:5000]
    link = g(im,'link_cliente').replace('http://','https://',1)
    rid = ref if ref not in seen else f"{ref}-{trans}"; seen.add(rid)
    rows.append({'id':rid,'title':title,'description':desc,'availability':'in stock',
      'condition':'new' if False else 'used','price':f"{price:.2f} BRL",'link':link,
      'image_link':fotos[0],'additional_image_link':','.join(fotos[1:11]),
      'brand':'Livia Reis Imóveis','google_product_category':'',
      'custom_label_0':'Venda' if trans=='V' else 'Locação','custom_label_1':tipo,'custom_label_2':bairro})
for r in rows: r.pop('google_product_category')
with open(out,'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows),'itens;', 'ignorados:', skipped)
