"""
Dashboard configuration for Unfold Admin
Provides statistics and widgets for the admin panel
"""
from django.db.models import Count, Sum, Avg, Q
from packages.product.models import Producto, Categoria


def dashboard_callback(request, context):
    """
    Callback function for the Unfold dashboard
    Returns statistics and widgets to display on the admin home page
    """

    # Estadísticas de productos
    total_productos = Producto.objects.filter(activo=True).count()
    productos_destacados = Producto.objects.filter(es_destacado=True, activo=True).count()
    productos_oferta = Producto.objects.filter(en_oferta=True, activo=True).count()
    productos_entrega_inmediata = Producto.objects.filter(entrega_inmediata=True, activo=True).count()
    productos_a_pedido = Producto.objects.filter(a_pedido=True, activo=True).count()

    # Estadísticas de categorías
    total_categorias = Categoria.objects.filter(activo=True).count()
    categorias_con_productos = Categoria.objects.filter(
        activo=True,
        productos__activo=True
    ).distinct().count()

    # Precio promedio
    precio_promedio = Producto.objects.filter(activo=True).aggregate(
        promedio=Avg('precio')
    )['promedio'] or 0

    # Top categorías con más productos
    top_categorias = Categoria.objects.filter(activo=True).annotate(
        num_productos=Count('productos', filter=Q(productos__activo=True))
    ).order_by('-num_productos')[:5]

    # Productos recientes
    productos_recientes = Producto.objects.filter(activo=True).order_by('-fecha_creacion')[:5]

    context.update({
        'estadisticas': {
            'total_productos': total_productos,
            'productos_destacados': productos_destacados,
            'productos_oferta': productos_oferta,
            'productos_entrega_inmediata': productos_entrega_inmediata,
            'productos_a_pedido': productos_a_pedido,
            'total_categorias': total_categorias,
            'categorias_con_productos': categorias_con_productos,
            'precio_promedio': round(precio_promedio, 2),
        },
        'top_categorias': top_categorias,
        'productos_recientes': productos_recientes,
    })

    return context
