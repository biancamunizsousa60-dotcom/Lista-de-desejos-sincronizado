import hashlib
import json
import os
import re
import time
import requests

SHOPEE_ENDPOINT = "https://open-api.affiliate.shopee.com.br/graphql"


def extrair_item_id(url_ou_texto: str):
    # Padrão 1: ...-i.123456.7890123
    match = re.search(r"-i\.\d+\.(\d+)", url_ou_texto)
    if match:
        return int(match.group(1))
    # Padrão 2: /product/123456/7890123 ou /opaanlp/123456/7890123
    match_alt = re.search(r"/(?:product|opaanlp)/\d+/(\d+)", url_ou_texto)
    if match_alt:
        return int(match_alt.group(1))
    # Padrão 3: parâmetro item_id=7890123 na query string
    match_param = re.search(r"[?&]item_id=(\d+)", url_ou_texto)
    if match_param:
        return int(match_param.group(1))
    if url_ou_texto.strip().isdigit():
        return int(url_ou_texto.strip())
    return None


def resolver_url_shopee(url: str) -> str:
    url = url.strip()
    if any(dom in url.lower() for dom in ["s.shopee", "shp.ee", "shope.ee"]):
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            resp = requests.get(url, headers=headers, allow_redirects=True, timeout=10)
            return resp.url
        except Exception as e:
            print(f"[SHOPEE] Erro ao expandir link curto ({url}): {e}")
    return url


def buscar_produto_shopee(link_produto: str):
    app_id = os.environ.get("SHOPEE_APP_ID", "").strip()
    secret = os.environ.get("SHOPEE_SECRET", "").strip()
    if not app_id or not secret:
        print("[SHOPEE] SHOPEE_APP_ID ou SHOPEE_SECRET ausentes no ambiente.")
        return None

    url_final = resolver_url_shopee(link_produto)
    print(f"[SHOPEE] URL resolvida: {url_final}")

    item_id = extrair_item_id(url_final)
    if not item_id:
        print(f"[SHOPEE] Nao foi possivel extrair itemId da URL: {url_final}")
        return None

    query = f"""
    query {{
      productOfferV2(itemId: {item_id}, limit: 1) {{
        nodes {{
          productName
          imageUrl
          priceMin
          offerLink
        }}
      }}
    }}
    """
    payload = json.dumps({"query": query}, separators=(",", ":"))

    timestamp = int(time.time())
    assinatura_base = f"{app_id}{timestamp}{payload}{secret}"
    signature = hashlib.sha256(assinatura_base.encode("utf-8")).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={app_id}, Timestamp={timestamp}, Signature={signature}",
    }

    try:
        response = requests.post(SHOPEE_ENDPOINT, data=payload, headers=headers, timeout=10)
        dados = response.json()

        if "errors" in dados:
            print(f"[SHOPEE] Erro GraphQL: {dados['errors']}")
            return None

        nodes = dados.get("data", {}).get("productOfferV2", {}).get("nodes", [])
        if not nodes:
            print(f"[SHOPEE] Nenhum produto retornado para itemId={item_id}. Resposta: {dados}")
            return None

        produto = nodes[0]
        preco_bruto = produto.get("priceMin")
        preco_formatado = f"R$ {float(preco_bruto):.2f}".replace(".", ",") if preco_bruto else "Ver no site"

        return {
            "nome": produto.get("productName", "Produto Shopee")[:250],
            "imagem_url": produto.get("imageUrl") or "https://placehold.co/400x400/18181b/ffffff?text=Sem+Imagem",
            "preco": preco_formatado,
            "link_afiliado": produto.get("offerLink") or link_produto,
        }
    except Exception as e:
        print(f"[SHOPEE] Falha na requisicao: {e}")
        return None