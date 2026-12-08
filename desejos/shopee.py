import hashlib
import json
import os
import re
import time
import urllib.request

SHOPEE_ENDPOINT = "https://open-api.affiliate.shopee.com.br/graphql"


def extrair_item_id(url_ou_texto: str):
    """Extrai o itemId de links padrão da Shopee (ex: ...-i.123456.7890123 ou /product/123456/7890123)."""
    match = re.search(r"-i\.\d+\.(\d+)", url_ou_texto)
    if match:
        return int(match.group(1))
    match_alt = re.search(r"/product/\d+/(\d+)", url_ou_texto)
    if match_alt:
        return int(match_alt.group(1))
    if url_ou_texto.strip().isdigit():
        return int(url_ou_texto.strip())
    return None


def buscar_produto_shopee(link_produto: str):
    """Consulta a API de Afiliados da Shopee e retorna título, foto e preço."""
    app_id = os.environ.get("SHOPEE_APP_ID", "").strip()
    secret = os.environ.get("SHOPEE_SECRET", "").strip()
    if not app_id or not secret:
        return None

    # Resolve links curtos (ex: s.shopee.com.br) para pegar a URL final com o ID
    url_final = link_produto.strip()
    if "s.shopee" in url_final or "shp.ee" in url_final:
        try:
            req_redirect = urllib.request.Request(url_final, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req_redirect, timeout=8) as resp:
                url_final = resp.geturl()
        except Exception:
            pass

    item_id = extrair_item_id(url_final)
    if not item_id:
        return None

    query = """
    query ($itemId: Int64) {
      productOfferV2(itemId: $itemId, limit: 1) {
        nodes {
          productName
          imageUrl
          priceMin
          priceMax
          offerLink
        }
      }
    }
    """
    payload = json.dumps(
        {"query": query, "variables": {"itemId": item_id}},
        separators=(",", ":"),
    )

    timestamp = int(time.time())
    assinatura_base = f"{app_id}{timestamp}{payload}{secret}"
    signature = hashlib.sha256(assinatura_base.encode("utf-8")).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={app_id}, Timestamp={timestamp}, Signature={signature}",
    }

    req = urllib.request.Request(
        SHOPEE_ENDPOINT,
        data=payload.encode("utf-8"),
        headers=headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            dados = json.loads(response.read().decode("utf-8"))
            nodes = dados.get("data", {}).get("productOfferV2", {}).get("nodes", [])
            if not nodes:
                return None

            produto = nodes[0]
            return {
                "nome": produto.get("productName"),
                "imagem": produto.get("imageUrl"),
                "preco": produto.get("priceMin"),
                "link_afiliado": produto.get("offerLink") or link_produto,
            }
    except Exception:
        return None