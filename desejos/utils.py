import urllib.parse
import requests
from bs4 import BeautifulSoup

# Substitua pelo seu ID de afiliado da Shopee
SEU_ID_AFILIADO_SHOPEE = "18392010000"

def gerar_link_afiliado(url):
    url_limpa = url.split('?')[0]
    if 'shopee.com' in url_limpa or 'shope.ee' in url_limpa:
        url_codificada = urllib.parse.quote(url_limpa, safe='')
        return f"https://s.shopee.com.br/an_redir?origin_link={url_codificada}&affiliate_id={SEU_ID_AFILIADO_SHOPEE}"
    return url_limpa

def detectar_origem(url):
    url_lower = url.lower()
    if 'shopee' in url_lower or 'shope.ee' in url_lower:
        return 'shopee'
    elif 'shein' in url_lower:
        return 'shein'
    return 'outro'

def extrair_dados_produto(url):
    # User-Agent de preview social (WhatsApp/Facebook) para evitar bloqueio de bot
    headers = {
        'User-Agent': 'facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)',
        'Accept-Language': 'pt-BR,pt;q=0.9',
    }
    dados = {
        'nome': 'Produto Importado',
        'imagem_url': 'https://placehold.co/400x400/18181b/ffffff?text=Sem+Imagem',
        'preco': 'Ver no site'
    }
    try:
        # allow_redirects=True resolve links curtos (ex: br.shp.ee)
        resp = requests.get(url, headers=headers, timeout=8, allow_redirects=True)
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        og_title = soup.find('meta', property='og:title') or soup.find('meta', attrs={'name': 'twitter:title'})
        og_image = soup.find('meta', property='og:image') or soup.find('meta', attrs={'name': 'twitter:image'})
        og_price = soup.find('meta', property='product:price:amount')
        
        if og_title and og_title.get('content'):
            titulo = og_title['content'].replace(' | Shopee Brasil', '').strip()
            dados['nome'] = titulo[:250]
            
        if og_image and og_image.get('content'):
            dados['imagem_url'] = og_image['content']
            
        if og_price and og_price.get('content'):
            dados['preco'] = f"R$ {og_price['content']}"
    except Exception as e:
        print(f"Erro ao extrair {url}: {e}")
        
    return dados