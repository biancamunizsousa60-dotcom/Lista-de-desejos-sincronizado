from django.db import models
from django.contrib.auth.models import User

class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    bio = models.CharField(max_length=160, blank=True)
    foto_perfil_url = models.URLField(default='https://via.placeholder.com/150')
    foto_capa_url = models.URLField(default='https://via.placeholder.com/1200x300')

    def __str__(self):
        return self.usuario.username

class Categoria(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    nome = models.CharField(max_length=50)

    def __str__(self):
        return self.nome

class Produto(models.Model):
    ORIGENS = [
        ('shopee', 'Shopee'),
        ('shein', 'Shein'),
        ('outro', 'Outra Loja'),
    ]
    dono = models.ForeignKey(User, on_delete=models.CASCADE, related_name='produtos')
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    nome = models.CharField(max_length=255)
    preco = models.CharField(max_length=50, blank=True)
    imagem_url = models.URLField(max_length=500)
    link_original = models.URLField(max_length=1000)
    link_afiliado = models.URLField(max_length=1000)
    origem = models.CharField(max_length=20, choices=ORIGENS, default='shopee')
    visivel = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']