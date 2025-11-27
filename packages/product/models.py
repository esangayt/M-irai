from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)  # Para URLs amigables

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='productos')
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)

    # Multimedia
    imagen = models.ImageField(upload_to='productos/')
    video = models.FileField(upload_to='videos/', blank=True, null=True)  # O usar URLField si es YouTube

    # Flags (Casillas de verificación solicitadas)
    entrega_inmediata = models.BooleanField(default=False, verbose_name="Entrega Inmediata")
    a_pedido = models.BooleanField(default=False, verbose_name="A Pedido")
    en_oferta = models.BooleanField(default=False, verbose_name="En Oferta")

    # Producto Destacado (Para la página principal)
    es_destacado = models.BooleanField(default=False, verbose_name="Destacado en Home")

    activo = models.BooleanField(default=True)  # Para ocultar sin borrar

    def __str__(self):
        return self.nombre