
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import FloodPrediction
from .serializers import FloodPredictionSerializer
from .services import calculate_flood_risk


class FloodPredictionListCreateView(generics.ListCreateAPIView):

    queryset = FloodPrediction.objects.all().order_by('-created_at')

    serializer_class = FloodPredictionSerializer

    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        rainfall = serializer.validated_data['rainfall_mm']

        risk_level, inundation_cm = calculate_flood_risk(
            rainfall
        )

        serializer.save(
            risk_level=risk_level,
            predicted_inundation_cm=inundation_cm
        )
