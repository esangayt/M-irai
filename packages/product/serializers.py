from rest_framework import serializers
from .models import Producto, Categoria, ProductoImagen, ProductoVideo, ConfiguracionSitio


class ProductoImagenSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductoImagen
        fields = ['id', 'imagen', 'orden', 'descripcion']


class ProductoVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductoVideo
        fields = ['id', 'video', 'url_youtube', 'titulo', 'orden']


class CategoriaSerializer(serializers.ModelSerializer):
    cantidad_productos = serializers.SerializerMethodField()

    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'slug', 'descripcion', 'imagen', 'orden', 'cantidad_productos']

    def get_cantidad_productos(self, obj):
        return obj.productos.filter(activo=True).count()


class ProductoListSerializer(serializers.ModelSerializer):
    """Serializer ligero para listados"""
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    precio_final = serializers.DecimalField(source='get_precio_final', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Producto
        fields = ['id', 'slug', 'nombre', 'descripcion_corta', 'precio', 'precio_oferta',
                  'precio_final', 'imagen_principal', 'categoria_nombre', 'entrega_inmediata',
                  'a_pedido', 'en_oferta', 'es_destacado']


class ProductoDetailSerializer(serializers.ModelSerializer):
    """Serializer completo para detalle de producto"""
    categoria = CategoriaSerializer(read_only=True)
    imagenes = ProductoImagenSerializer(many=True, read_only=True)
    videos = ProductoVideoSerializer(many=True, read_only=True)
    precio_final = serializers.DecimalField(source='get_precio_final', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Producto
        fields = ['id', 'slug', 'nombre', 'codigo_sku', 'descripcion', 'descripcion_corta',
                  'precio', 'precio_oferta', 'precio_final', 'imagen_principal', 'categoria',
                  'imagenes', 'videos', 'entrega_inmediata', 'a_pedido', 'en_oferta',
                  'es_destacado', 'fecha_creacion']


class ConfiguracionSitioSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracionSitio
        fields = '__all__'

