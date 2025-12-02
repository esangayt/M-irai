from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Q
from import_export import resources, fields
from import_export.admin import ImportExportModelAdmin
from unfold.admin import ModelAdmin, TabularInline
from unfold.contrib.import_export.forms import ExportForm, ImportForm, SelectableFieldsExportForm
from unfold.decorators import display

from .models import Producto, Categoria, ProductoImagen, ProductoVideo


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
        import_id_fields = ('id',)
        skip_unchanged = True
        report_skipped = True

    def before_import_row(self, row, **kwargs):
        """Procesamiento antes de importar cada fila"""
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
class ProductoImagenInline(TabularInline):
    model = ProductoImagen
    extra = 1
    fields = ('imagen', 'orden', 'descripcion')
    classes = ['collapse']


class ProductoVideoInline(TabularInline):
    model = ProductoVideo
    extra = 1
    fields = ('video', 'url_youtube', 'titulo', 'orden')
    classes = ['collapse']


# Admin de Producto
@admin.register(Producto)
class ProductoAdmin(ModelAdmin, ImportExportModelAdmin):
    import_form_class = ImportForm
    export_form_class = SelectableFieldsExportForm
    resource_class = ProductoResource

    list_display = (
        'display_imagen',
        'codigo_sku',
        'nombre',
        'categoria',
        'display_precio',
        'display_precio_oferta',
        'display_precio_final',
        'display_badges',
        'activo'
    )

    list_filter = (
        'categoria',
        'es_destacado',
        'entrega_inmediata',
        'a_pedido',
        'en_oferta',
        'activo',
        ('fecha_creacion', admin.DateFieldListFilter),
    )

    search_fields = ('nombre', 'codigo_sku', 'descripcion', 'categoria__nombre')
    list_editable = ('activo',)
    prepopulated_fields = {'slug': ('nombre',)}
    inlines = [ProductoImagenInline, ProductoVideoInline]
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion', 'display_preview')

    actions = [
        'activar_productos',
        'desactivar_productos',
        'marcar_destacado',
        'desmarcar_destacado',
        'marcar_oferta',
        'desmarcar_oferta',
    ]

    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'codigo_sku', 'categoria'),
            'classes': ['tab'],
        }),
        ('Descripción', {
            'fields': ('descripcion_corta', 'descripcion'),
            'classes': ['tab'],
        }),
        ('Multimedia', {
            'fields': ('imagen_principal', 'display_preview'),
            'classes': ['tab'],
        }),
        ('Precios', {
            'fields': ('precio', 'precio_oferta', 'en_oferta'),
            'classes': ['tab'],
        }),
        ('Características', {
            'fields': (
                'entrega_inmediata',
                'a_pedido',
                'es_destacado',
                'orden_destacado'
            ),
            'classes': ['tab'],
        }),
        ('Estado y Fechas', {
            'fields': ('activo', 'fecha_creacion', 'fecha_actualizacion'),
            'classes': ['tab'],
        }),
    )

    @display(description="Imagen", ordering="imagen_principal")
    def display_imagen(self, obj):
        if obj.imagen_principal:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />',
                obj.imagen_principal.url
            )
        return format_html('<div style="width: 50px; height: 50px; background: #e5e7eb; border-radius: 4px;"></div>')

    @display(description="Precio", ordering="precio")
    def display_precio(self, obj):
        return format_html(
            '<span style="font-weight: 600;">${}</span>',
            obj.precio
        )

    @display(description="Precio Oferta", ordering="precio_oferta")
    def display_precio_oferta(self, obj):
        if obj.precio_oferta and obj.en_oferta:
            return format_html(
                '<span style="color: #ef4444; font-weight: 600;">${}</span>',
                obj.precio_oferta
            )
        return "-"

    @display(description="Precio Final")
    def display_precio_final(self, obj):
        precio_final = obj.get_precio_final()
        ahorro = obj.ahorro
        if ahorro > 0:
            return format_html(
                '<div><span style="font-weight: 700; color: #10b981;">${}</span><br>'
                '<small style="color: #6b7280;">Ahorro: ${}</small></div>',
                precio_final, ahorro
            )
        return format_html('<span style="font-weight: 600;">${}</span>', precio_final)

    @display(description="Estado")
    def display_badges(self, obj):
        badges = []
        if obj.es_destacado:
            badges.append('<span style="background: #fbbf24; color: #78350f; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">⭐ Destacado</span>')
        if obj.en_oferta:
            badges.append('<span style="background: #ef4444; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">🔥 Oferta</span>')
        if obj.entrega_inmediata:
            badges.append('<span style="background: #10b981; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">⚡ Entrega</span>')
        if obj.a_pedido:
            badges.append('<span style="background: #3b82f6; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">📦 A Pedido</span>')

        return format_html(' '.join(badges) if badges else '-')

    @display(description="Vista Previa")
    def display_preview(self, obj):
        if obj.imagen_principal:
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 300px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);" />',
                obj.imagen_principal.url
            )
        return "Sin imagen"

    @admin.action(description="✅ Activar productos seleccionados")
    def activar_productos(self, request, queryset):
        queryset.update(activo=True)
        self.message_user(request, f"{queryset.count()} productos activados correctamente.")

    @admin.action(description="❌ Desactivar productos seleccionados")
    def desactivar_productos(self, request, queryset):
        queryset.update(activo=False)
        self.message_user(request, f"{queryset.count()} productos desactivados correctamente.")

    @admin.action(description="⭐ Marcar como destacado")
    def marcar_destacado(self, request, queryset):
        queryset.update(es_destacado=True)
        self.message_user(request, f"{queryset.count()} productos marcados como destacados.")

    @admin.action(description="⭐ Desmarcar como destacado")
    def desmarcar_destacado(self, request, queryset):
        queryset.update(es_destacado=False)
        self.message_user(request, f"{queryset.count()} productos desmarcados como destacados.")

    @admin.action(description="🔥 Marcar en oferta")
    def marcar_oferta(self, request, queryset):
        queryset.update(en_oferta=True)
        self.message_user(request, f"{queryset.count()} productos marcados en oferta.")

    @admin.action(description="🔥 Desmarcar oferta")
    def desmarcar_oferta(self, request, queryset):
        queryset.update(en_oferta=False)
        self.message_user(request, f"{queryset.count()} productos desmarcados de oferta.")

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('categoria')


# Admin de Categoría
@admin.register(Categoria)
class CategoriaAdmin(ModelAdmin, ImportExportModelAdmin):
    import_form_class = ImportForm
    export_form_class = SelectableFieldsExportForm
    resource_class = CategoriaResource

    list_display = (
        'display_imagen',
        'nombre',
        'display_productos_count',
        'orden',
        'activo'
    )
    list_filter = ('activo',)
    search_fields = ('nombre', 'descripcion')
    list_editable = ('orden', 'activo')
    prepopulated_fields = {'slug': ('nombre',)}
    readonly_fields = ('display_preview',)

    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'descripcion', 'orden', 'activo'),
            'classes': ['tab'],
        }),
        ('Multimedia', {
            'fields': ('imagen', 'display_preview'),
            'classes': ['tab'],
        }),
    )

    @display(description="Imagen", ordering="imagen")
    def display_imagen(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px;  border-radius: 4px;" />',
                obj.imagen.url
            )
        return format_html('<div style="width: 50px; height: 50px; background: #e5e7eb; border-radius: 4px; display: flex; align-items: center; justify-content: center; font-size: 20px;">📁</div>')

    @display(description="Productos", ordering="productos_count")
    def display_productos_count(self, obj):
        count = obj.productos.filter(activo=True).count()
        total = obj.productos.count()
        return format_html(
            '<span style="font-weight: 600;">{}</span> <small style="color: #6b7280;">/ {}</small>',
            count, total
        )

    @display(description="Vista Previa")
    def display_preview(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="max-width: 300px; max-height: 300px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);" />',
                obj.imagen.url
            )
        return "Sin imagen"

    def get_queryset(self, request):
        from django.db.models import Count
        return super().get_queryset(request).annotate(
            productos_count=Count('productos', filter=Q(productos__activo=True))
        )


# Admin de ProductoImagen
@admin.register(ProductoImagen)
class ProductoImagenAdmin(ModelAdmin):
    list_display = ('display_imagen', 'producto', 'orden', 'descripcion')
    list_filter = ('producto__categoria',)
    search_fields = ('producto__nombre', 'descripcion')
    list_editable = ('orden',)

    @display(description="Imagen", ordering="imagen")
    def display_imagen(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px;" />',
                obj.imagen.url
            )
        return "-"


# Admin de ProductoVideo
@admin.register(ProductoVideo)
class ProductoVideoAdmin(ModelAdmin):
    list_display = ('producto', 'titulo', 'display_tipo', 'orden')
    list_filter = ('producto__categoria',)
    search_fields = ('producto__nombre', 'titulo')
    list_editable = ('orden',)

    @display(description="Tipo")
    def display_tipo(self, obj):
        if obj.video:
            return format_html('<span style="background: #8b5cf6; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">📹 Archivo</span>')
        elif obj.url_youtube:
            return format_html('<span style="background: #ef4444; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">▶️ YouTube</span>')
        return "-"
