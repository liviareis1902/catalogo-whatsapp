# Catálogo WhatsApp – Reis Imóveis

Arquivos CSV no formato de catálogo de produtos da Meta, gerados a partir do feed XML do site.

- `catalogo_whatsapp.csv`: todos os imóveis
- `catalogo_locacao.csv`: só locação

Gerar: `python3 scripts/xml2meta.py feed.xml saida.csv [L|V]`
