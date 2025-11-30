from rest_framework import serializers

from packages.home.models import ConfiguracionSitio


class ConfiguracionSitioSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracionSitio
        fields = '__all__'
