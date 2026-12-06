from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('adicionar/', views.adicionar_produto, name='adicionar_produto'),
    path('importar-direto/', views.importar_direto, name='importar_direto'),
    path('editar-perfil/', views.editar_perfil, name='editar_perfil'),
    path('editar/<int:produto_id>/', views.editar_produto, name='editar_produto'),
    path('ocultar/<int:produto_id>/', views.alternar_visibilidade, name='alternar_visibilidade'),
    path('excluir/<int:produto_id>/', views.excluir_produto, name='excluir_produto'),
    path('salvar-na-minha/<int:produto_id>/', views.clonar_para_minha_lista, name='clonar_produto'),
    path('<str:username>/', views.vitrine, name='vitrine'),
]