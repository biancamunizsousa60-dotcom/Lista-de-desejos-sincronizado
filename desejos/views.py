from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Produto, Categoria, Perfil
from .utils import gerar_link_afiliado, detectar_origem, extrair_dados_produto
from .shopee import buscar_produto_shopee


def home(request):
    if request.user.is_authenticated:
        return redirect('vitrine', username=request.user.username)
    usuarios = User.objects.all()[:12]
    return render(request, 'desejos/base.html', {'usuarios': usuarios})


def vitrine(request, username):
    dono = get_object_or_404(User, username=username)
    perfil, _ = Perfil.objects.get_or_create(usuario=dono)
    categorias = Categoria.objects.filter(usuario=dono)
    
    cat_id = request.GET.get('categoria')
    if request.user == dono:
        produtos = Produto.objects.filter(dono=dono)
    else:
        produtos = Produto.objects.filter(dono=dono, visivel=True)
        
    if cat_id:
        produtos = produtos.filter(categoria_id=cat_id)

    return render(request, 'desejos/perfil.html', {
        'dono': dono,
        'perfil': perfil,
        'produtos': produtos,
        'categorias': categorias,
        'eh_dono': request.user == dono
    })


@login_required
def adicionar_produto(request):
    if request.method == 'POST':
        links_texto = request.POST.get('links', '')
        preco_manual = request.POST.get('preco', '')
        cat_nome = request.POST.get('categoria', '').strip()
        
        categoria = None
        if cat_nome:
            categoria, _ = Categoria.objects.get_or_create(usuario=request.user, nome=cat_nome)

        for linha in links_texto.splitlines():
            url = linha.strip()
            if 'http' in url:
                # Extrai apenas a URL caso venha com texto compartilhado do app
                url_limpa = 'http' + url.split('http', 1)[1].split()[0]
                origem = detectar_origem(url_limpa)

                # Tenta buscar via API oficial se for link da Shopee
                dados_shopee = None
                if 'shopee' in url_limpa.lower() or 'shp.ee' in url_limpa.lower():
                    dados_shopee = buscar_produto_shopee(url_limpa)

                if dados_shopee:
                    nome_final = dados_shopee['nome']
                    preco_final = preco_manual if preco_manual else dados_shopee['preco']
                    imagem_final = dados_shopee['imagem_url']
                    afiliado_final = dados_shopee['link_afiliado']
                else:
                    # Fallback para o extrator padrão (outras lojas ou caso a API não retorne)
                    info = extrair_dados_produto(url_limpa)
                    nome_final = info['nome']
                    preco_final = preco_manual if preco_manual else info['preco']
                    imagem_final = info['imagem_url']
                    afiliado_final = gerar_link_afiliado(url_limpa)

                Produto.objects.create(
                    dono=request.user,
                    categoria=categoria,
                    nome=nome_final,
                    preco=preco_final,
                    imagem_url=imagem_final,
                    link_original=url_limpa,
                    link_afiliado=afiliado_final,
                    origem=origem
                )
    return redirect('vitrine', username=request.user.username)


@login_required
def importar_direto(request):
    url = request.GET.get('url', '')
    nome = request.GET.get('nome', 'Produto Importado')
    img = request.GET.get('img', '')
    preco = request.GET.get('preco', 'Ver no site')
    
    if url:
        Produto.objects.create(
            dono=request.user,
            nome=nome[:250],
            preco=preco if preco else 'Ver no site',
            imagem_url=img if img else 'https://placehold.co/400x400/18181b/ffffff?text=Sem+Imagem',
            link_original=url,
            link_afiliado=gerar_link_afiliado(url),
            origem=detectar_origem(url)
        )
    return redirect('vitrine', username=request.user.username)


@login_required
def alternar_visibilidade(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id, dono=request.user)
    produto.visivel = not produto.visivel
    produto.save()
    return redirect('vitrine', username=request.user.username)


@login_required
def excluir_produto(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id, dono=request.user)
    produto.delete()
    return redirect('vitrine', username=request.user.username)


@login_required
def clonar_para_minha_lista(request, produto_id):
    original = get_object_or_404(Produto, id=produto_id)
    Produto.objects.create(
        dono=request.user,
        nome=original.nome,
        preco=original.preco,
        imagem_url=original.imagem_url,
        link_original=original.link_original,
        link_afiliado=original.link_afiliado,
        origem=original.origem
    )
    return redirect('vitrine', username=request.user.username)


@login_required
def editar_produto(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id, dono=request.user)
    if request.method == 'POST':
        produto.nome = request.POST.get('nome', produto.nome)
        produto.preco = request.POST.get('preco', produto.preco)
        nova_img = request.POST.get('imagem_url', '').strip()
        if nova_img:
            produto.imagem_url = nova_img
        produto.save()
    return redirect('vitrine', username=request.user.username)


@login_required
def editar_perfil(request):
    perfil, _ = Perfil.objects.get_or_create(usuario=request.user)
    if request.method == 'POST':
        perfil.bio = request.POST.get('bio', perfil.bio)
        if request.POST.get('foto_perfil_url'):
            perfil.foto_perfil_url = request.POST.get('foto_perfil_url')
        if request.POST.get('foto_capa_url'):
            perfil.foto_capa_url = request.POST.get('foto_capa_url')
        perfil.save()
    return redirect('vitrine', username=request.user.username)