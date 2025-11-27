from django.contrib import admin
from import_export import resources, fields
from import_export.admin import ImportExportModelAdmin
from .models import Producto, Categoria, ProductoImagen, ProductoVideo, ConfiguracionSitio


# Recursos para importación/exportación de Excel
class ProductoResource(resources.ModelResource):
    categoria = fields.Field(
        column_name='categoria',
        attribute='categoria',
        widget=resources.widgets.ForeignKeyWidget(Categoria, 'nombre')
    )

    class Meta:
        model = Producto
        fields = ('id', 'codigo_sku', 'nombre', 'categoria', 'descripcion', 'descripcion_corta',
                  'precio', 'precio_oferta', 'entrega_inmediata', 'a_pedido', 'en_oferta',
                  'es_destacado', 'activo')
        import_id_fields = ('id',)  # Usar ID para actualizar precios existentes
        skip_unchanged = True
        report_skipped = True

    def before_import_row(self, row, **kwargs):
        """Procesamiento antes de importar cada fila"""
        # Convertir valores booleanos
        for field in ['entrega_inmediata', 'a_pedido', 'en_oferta', 'es_destacado', 'activo']:
            if field in row:
                value = str(row[field]).lower()
                row[field] = value in ['true', '1', 'si', 'sí', 'yes']


class CategoriaResource(resources.ModelResource):
    class Meta:
        model = Categoria
        fields = ('id', 'nombre', 'descripcion', 'orden', 'activo')
        import_id_fields = ('id',)


# Inlines para imágenes y videos
class ProductoImagenInline(admin.TabularInline):
    model = ProductoImagen
    extra = 1
    fields = ('imagen', 'orden', 'descripcion')


class ProductoVideoInline(admin.TabularInline):
    model = ProductoVideo
    extra = 1
    fields = ('video', 'url_youtube', 'titulo', 'orden')


# Admin de Producto
@admin.register(Producto)
class ProductoAdmin(ImportExportModelAdmin):
    resource_class = ProductoResource
    list_display = ('codigo_sku', 'nombre', 'categoria', 'precio', 'get_precio_final',
                    'es_destacado', 'entrega_inmediata', 'a_pedido', 'en_oferta', 'activo')
    list_filter = ('categoria', 'es_destacado', 'entrega_inmediata', 'a_pedido', 'en_oferta', 'activo')
    search_fields = ('nombre', 'codigo_sku', 'descripcion')
    list_editable = ('precio', 'es_destacado', 'entrega_inmediata', 'en_oferta', 'activo')
    prepopulated_fields = {'slug': ('nombre',)}
    inlines = [ProductoImagenInline, ProductoVideoInline]

    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'codigo_sku', 'categoria', 'descripcion', 'descripcion_corta')
        }),
        ('Multimedia', {
            'fields': ('imagen_principal',)
        }),
        ('Precios', {
            'fields': ('precio', 'precio_oferta', 'en_oferta')
        }),
        ('Características', {
            'fields': ('entrega_inmediata', 'a_pedido', 'es_destacado', 'orden_destacado')
        }),
        ('Estado', {
            'fields': ('activo',)
        }),
    )

    def get_precio_final(self, obj):
        return f"${obj.get_precio_final()}"
    get_precio_final.short_description = "Precio Final"


# Admin de Categoría
@admin.register(Categoria)
class CategoriaAdmin(ImportExportModelAdmin):
    resource_class = CategoriaResource
    list_display = ('nombre', 'orden', 'activo')
    search_fields = ('nombre',)
    list_editable = ('orden', 'activo')
    prepopulated_fields = {'slug': ('nombre',)}
    fieldsets = (
        (None, {
            'fields': ('nombre', 'slug', 'descripcion', 'imagen', 'orden', 'activo')
        }),
    )


# Admin de Imágenes adicionales
@admin.register(ProductoImagen)
class ProductoImagenAdmin(admin.ModelAdmin):
    list_display = ('producto', 'orden', 'descripcion')
    list_filter = ('producto__categoria',)
    search_fields = ('producto__nombre', 'descripcion')


# Admin de Videos
@admin.register(ProductoVideo)
class ProductoVideoAdmin(admin.ModelAdmin):
    list_display = ('producto', 'titulo', 'orden')
    list_filter = ('producto__categoria',)
    search_fields = ('producto__nombre', 'titulo')


# Admin de Configuración del Sitio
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
        # Solo permitir una configuración
        return not ConfiguracionSitio.objects.exists()

    def has_delete_permission(self, request, obj=None):
        # No permitir eliminar la configuración
        return False
