from rest_framework import serializers
from .models import FloodPrediction


class FloodPredictionSerializer(serializers.ModelSerializer):

    class Meta:
        model = FloodPrediction
        fields = '__all__'
