from django.db import models
from django.utils.text import slugify


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    descripcion = models.TextField(blank=True)
    imagen = models.ImageField(upload_to='categorias/', blank=True, null=True)
    orden = models.IntegerField(default=0, help_text="Orden de aparición en el catálogo")
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ['orden', 'nombre']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='productos')
    nombre = models.CharField(max_length=200)
    slug = models.SlugField(blank=True, db_index=True)  # Temporalmente sin unique
    codigo_sku = models.CharField(max_length=100, blank=True, verbose_name="Código SKU")
    descripcion = models.TextField(blank=True)
    descripcion_corta = models.CharField(max_length=300, blank=True, help_text="Descripción breve para listados")
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    precio_oferta = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Precio en Oferta")

    # Multimedia principal
    imagen_principal = models.ImageField(upload_to='productos/', verbose_name="Imagen Principal", blank=True, null=True)

    # Flags (Casillas de verificación solicitadas)
    entrega_inmediata = models.BooleanField(default=False, verbose_name="Entrega Inmediata")
    a_pedido = models.BooleanField(default=False, verbose_name="A Pedido")
    en_oferta = models.BooleanField(default=False, verbose_name="En Oferta")

    # Producto Destacado (Para la página principal)
    es_destacado = models.BooleanField(default=False, verbose_name="Destacado en Home")
    orden_destacado = models.IntegerField(default=0, help_text="Orden de aparición en destacados")

    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True, null=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['-fecha_creacion']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.nombre)
            slug = base_slug
            counter = 1
            # Asegurar slug único
            while Producto.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def ahorro(self):
        if self.en_oferta and self.precio_oferta:
            return self.precio - self.precio_oferta
        return 0

    def __str__(self):
        return self.nombre

    def get_precio_final(self):
        """Retorna el precio en oferta si está activa, sino el precio normal"""
        if self.en_oferta and self.precio_oferta:
            return self.precio_oferta
        return self.precio


class ProductoImagen(models.Model):
    """Modelo para múltiples imágenes por producto"""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='imagenes')
    imagen = models.ImageField(upload_to='productos/galeria/')
    orden = models.IntegerField(default=0)
    descripcion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Imagen del Producto"
        verbose_name_plural = "Imágenes del Producto"
        ordering = ['orden']

    def __str__(self):
        return f"Imagen de {self.producto.nombre}"


class ProductoVideo(models.Model):
    """Modelo para múltiples videos por producto"""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='videos')
    video = models.FileField(upload_to='productos/videos/', blank=True, null=True, help_text="Subir archivo de video")
    url_youtube = models.URLField(blank=True, null=True, help_text="O pegar URL de YouTube")
    titulo = models.CharField(max_length=200, blank=True)
    orden = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Video del Producto"
        verbose_name_plural = "Videos del Producto"
        ordering = ['orden']

    def __str__(self):
        return f"Video de {self.producto.nombre}"


class ConfiguracionSitio(models.Model):
    """Configuración general del sitio web"""
    # Banner Principal
    banner_titulo = models.CharField(max_length=200, default="Bienvenido a nuestro catálogo")
    banner_subtitulo = models.CharField(max_length=300, blank=True)
    banner_imagen = models.ImageField(upload_to='banners/', blank=True, null=True)
    banner_activo = models.BooleanField(default=True)

    # Redes Sociales
    facebook_url = models.URLField(blank=True, verbose_name="URL de Facebook")
    instagram_url = models.URLField(blank=True, verbose_name="URL de Instagram")
    twitter_url = models.URLField(blank=True, verbose_name="URL de Twitter")
    linkedin_url = models.URLField(blank=True, verbose_name="URL de LinkedIn")
    youtube_url = models.URLField(blank=True, verbose_name="URL de YouTube")

    # WhatsApp
    whatsapp_numero = models.CharField(max_length=20, blank=True, help_text="Número con código de país, ej: +521234567890")
    whatsapp_mensaje_default = models.TextField(default="Hola, estoy interesado en sus productos", verbose_name="Mensaje por defecto de WhatsApp")
    whatsapp_activo = models.BooleanField(default=True)

    # Información general
    nombre_empresa = models.CharField(max_length=200, default="Mi Empresa")
    email_contacto = models.EmailField(blank=True)
    telefono_contacto = models.CharField(max_length=50, blank=True)
    direccion = models.TextField(blank=True)

    #Footer
    anio = models.CharField(max_length=4, blank=True)

    # Metadata SEO
    meta_descripcion = models.TextField(blank=True, help_text="Descripción para motores de búsqueda")
    meta_keywords = models.CharField(max_length=300, blank=True, help_text="Palabras clave separadas por comas")

    class Meta:
        verbose_name = "Configuración del Sitio"
        verbose_name_plural = "Configuración del Sitio"

    def __str__(self):
        return "Configuración del Sitio"

    def save(self, *args, **kwargs):
        # Asegurar que solo exista una instancia
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        """Obtener o crear la configuración del sitio"""
        config, created = cls.objects.get_or_create(pk=1)
        return config
