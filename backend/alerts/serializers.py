
from rest_framework import serializers
from .models import RainfallAlert


class RainfallAlertSerializer(serializers.ModelSerializer):

    class Meta:
        model = RainfallAlert
        fields = '__all__'
        read_only_fields = ['id', 'created_at']
