from django.db import models

# Create your models here.
class ConfiguracionSitio(models.Model):  # Cambiado de TenantMixin a models.Model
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
