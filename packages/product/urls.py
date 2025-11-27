from django.urls import path
from .views import HomeView, ProductoListView, ProductoDetailView

app_name = 'product'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('productos/', ProductoListView.as_view(), name='producto_list'),
    path('productos/categoria/<slug:categoria_slug>/', ProductoListView.as_view(), name='producto_list_categoria'),
    path('producto/<slug:slug>/', ProductoDetailView.as_view(), name='producto_detail'),
]

