from rest_framework import viewsets
from rest_framework.response import Response

from packages.home.models import ConfiguracionSitio
from packages.home.serializers import ConfiguracionSitioSerializer


# Create your views here.
class ConfiguracionSitioViewSet(viewsets.ReadOnlyModelViewSet):
    """API ViewSet para configuración del sitio"""
    queryset = ConfiguracionSitio.objects.all()
    serializer_class = ConfiguracionSitioSerializer

    def list(self, request, *args, **kwargs):
        """Retornar siempre la configuración única"""
        config = ConfiguracionSitio.get_config()
        serializer = self.get_serializer(config)
        return Response(serializer.data)
