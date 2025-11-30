from django.contrib import admin

from packages.home.models import ConfiguracionSitio


@admin.register(ConfiguracionSitio)
class ConfiguracionSitioAdmin(admin.ModelAdmin):
    list_display = ('nombre_empresa', 'email_contacto', 'telefono_contacto', 'banner_activo', 'whatsapp_activo', 'anio')
    fieldsets = (
        ('Banner Principal', {
            'fields': ('banner_titulo', 'banner_subtitulo', 'banner_imagen', 'banner_activo')
        }),
        ('Redes Sociales', {
            'fields': ('facebook_url', 'instagram_url', 'twitter_url', 'linkedin_url', 'youtube_url')
        }),
        ('WhatsApp', {
            'fields': ('whatsapp_numero', 'whatsapp_mensaje_default', 'whatsapp_activo')
        }),
        ('Información de Contacto', {
            'fields': ('nombre_empresa', 'email_contacto', 'telefono_contacto', 'direccion')
        }),
        ('Footer', {
            'fields': ('anio',)
        }),
        ('SEO', {
            'fields': ('meta_descripcion', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        return not ConfiguracionSitio.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
