from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Producto, Categoria, ConfiguracionSitio
from .serializers import (ProductoListSerializer, ProductoDetailSerializer,
                          CategoriaSerializer, ConfiguracionSitioSerializer)


# ============ VISTAS WEB (Templates HTML) ============

class HomeView(ListView):
    """Vista principal del catálogo con productos destacados"""
    model = Producto
    template_name = 'product/home.html'
    context_object_name = 'productos_destacados'

    def get_queryset(self):
        return Producto.objects.filter(
            activo=True,
            es_destacado=True
        ).select_related('categoria').order_by('orden_destacado', '-fecha_creacion')[:12]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['config'] = ConfiguracionSitio.get_config()
        context['categorias'] = Categoria.objects.filter(activo=True)
        context['productos_recientes'] = Producto.objects.filter(
            activo=True
        ).select_related('categoria').order_by('-fecha_creacion')[:8]
        return context


class ProductoListView(ListView):
    """Vista de listado de productos con filtros"""
    model = Producto
    template_name = 'product/producto_list.html'
    context_object_name = 'productos'
    paginate_by = 12

    def get_queryset(self):
        queryset = Producto.objects.filter(activo=True).select_related('categoria')

        # Filtro por categoría
        categoria_slug = self.kwargs.get('categoria_slug')
        if categoria_slug:
            queryset = queryset.filter(categoria__slug=categoria_slug)

        # Filtros por características
        if self.request.GET.get('entrega_inmediata'):
            queryset = queryset.filter(entrega_inmediata=True)
        if self.request.GET.get('a_pedido'):
            queryset = queryset.filter(a_pedido=True)
        if self.request.GET.get('en_oferta'):
            queryset = queryset.filter(en_oferta=True)

        # Búsqueda
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(nombre__icontains=search)

        # Ordenamiento
        orden = self.request.GET.get('orden', '-fecha_creacion')
        queryset = queryset.order_by(orden)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['config'] = ConfiguracionSitio.get_config()
        context['categorias'] = Categoria.objects.filter(activo=True)

        # Categoría actual si existe
        categoria_slug = self.kwargs.get('categoria_slug')
        if categoria_slug:
            context['categoria_actual'] = get_object_or_404(Categoria, slug=categoria_slug)

        # Mantener filtros activos
        context['filtros_activos'] = {
            'entrega_inmediata': self.request.GET.get('entrega_inmediata'),
            'a_pedido': self.request.GET.get('a_pedido'),
            'en_oferta': self.request.GET.get('en_oferta'),
            'search': self.request.GET.get('search', ''),
            'orden': self.request.GET.get('orden', '-fecha_creacion'),
        }

        return context


class ProductoDetailView(DetailView):
    """Vista de detalle de un producto"""
    model = Producto
    template_name = 'product/producto_detail.html'
    context_object_name = 'producto'
    slug_field = 'slug'

    def get_queryset(self):
        return Producto.objects.filter(activo=True).select_related('categoria').prefetch_related('imagenes', 'videos')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['config'] = ConfiguracionSitio.get_config()
        context['categorias'] = Categoria.objects.filter(activo=True)

        # Productos relacionados de la misma categoría
        context['productos_relacionados'] = Producto.objects.filter(
            activo=True,
            categoria=self.object.categoria
        ).exclude(id=self.object.id)[:4]

        return context


# ============ VISTAS API REST ============

class ProductoViewSet(viewsets.ReadOnlyModelViewSet):
    """API ViewSet para productos con filtros"""
    queryset = Producto.objects.filter(activo=True).select_related('categoria').prefetch_related('imagenes', 'videos')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['categoria', 'entrega_inmediata', 'a_pedido', 'en_oferta', 'es_destacado']
    search_fields = ['nombre', 'descripcion', 'codigo_sku']
    ordering_fields = ['precio', 'fecha_creacion', 'nombre']
    ordering = ['-fecha_creacion']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductoDetailSerializer
        return ProductoListSerializer

    @action(detail=False, methods=['get'])
    def destacados(self, request):
        """Endpoint para obtener solo productos destacados"""
        productos = self.queryset.filter(es_destacado=True).order_by('orden_destacado', '-fecha_creacion')
        serializer = ProductoListSerializer(productos, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def ofertas(self, request):
        """Endpoint para obtener solo productos en oferta"""
        productos = self.queryset.filter(en_oferta=True)
        serializer = ProductoListSerializer(productos, many=True, context={'request': request})
        return Response(serializer.data)


class CategoriaViewSet(viewsets.ReadOnlyModelViewSet):
    """API ViewSet para categorías"""
    queryset = Categoria.objects.filter(activo=True)
    serializer_class = CategoriaSerializer
    lookup_field = 'slug'

    @action(detail=True, methods=['get'])
    def productos(self, request, slug=None):
        """Obtener productos de una categoría específica"""
        categoria = self.get_object()
        productos = Producto.objects.filter(activo=True, categoria=categoria)
        serializer = ProductoListSerializer(productos, many=True, context={'request': request})
        return Response(serializer.data)


class ConfiguracionSitioViewSet(viewsets.ReadOnlyModelViewSet):
    """API ViewSet para configuración del sitio"""
    queryset = ConfiguracionSitio.objects.all()
    serializer_class = ConfiguracionSitioSerializer

    def list(self, request, *args, **kwargs):
        """Retornar siempre la configuración única"""
        config = ConfiguracionSitio.get_config()
        serializer = self.get_serializer(config)
        return Response(serializer.data)
