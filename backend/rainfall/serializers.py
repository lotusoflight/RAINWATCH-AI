
from rest_framework import serializers
from .models import RainfallRecord


class RainfallRecordSerializer(serializers.ModelSerializer):

    class Meta:
        model = RainfallRecord
        fields = '__all__'
