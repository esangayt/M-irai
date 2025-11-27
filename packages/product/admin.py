from django.contrib import admin

# Register your models here.
# admin.py
from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Producto, Categoria


# Definir cómo se mapea el Excel al Modelo
class ProductoResource(resources.ModelResource):
    class Meta:
        model = Producto
        fields = ('id', 'nombre', 'precio', 'categoria', 'entrega_inmediata', 'en_oferta')
        import_id_fields = ('id',) # Usar ID para actualizar precios existentes en vez de crear nuevos

@admin.register(Producto)
class ProductoAdmin(ImportExportModelAdmin):
    resource_class = ProductoResource
    list_display = ('nombre', 'precio', 'categoria', 'es_destacado', 'en_oferta')
    list_filter = ('categoria', 'entrega_inmediata', 'en_oferta', 'es_destacado')
    search_fields = ('nombre',)
    list_editable = ('precio', 'es_destacado') # Permite editar rápido desde la lista

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)
