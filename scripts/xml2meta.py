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
    d = re.sub(r'[ \t]+', ' ', d); d = '\n'.join(l.strip() for l in d.split('\n') if l.strip())
    info = [f"Ref: {ref}"]
    for lab, t in [('Área útil','area_util'),('Área total','area_total')]:
        v=g(im,t)
        if v and v!='0': info.append(f"{lab}: {v} m²")
    for lab,t in [('Quartos','quartos'),('Suítes','suites'),('Banheiros','banheiro'),('Vagas','garagem')]:
        v=g(im,t)
        if v and v!='0': info.append(f"{lab}: {v}")
    c=num(g(im,'valor_condominio')); i=num(g(im,'valor_iptu'))
    if c>0: info.append(f"Condomínio: R$ {c:,.2f}".replace(',','X').replace('.',',').replace('X','.'))
    if i>0: info.append(f"IPTU: R$ {i:,.2f}".replace(',','X').replace('.',',').replace('X','.'))
    if trans=='L': info.append("Valor mensal de locação")
    desc = (' | '.join(info) + '\n\n' + d)[:5000]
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
