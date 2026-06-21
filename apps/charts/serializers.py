from rest_framework import serializers
from .models import ChartResult

class ChartResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChartResult
        fields = '__all__'

class GenerateChartSerializer(serializers.Serializer):
    chart_type = serializers.CharField()
    title = serializers.CharField()
    x_column = serializers.CharField()
    y_column = serializers.CharField()
    aggregation = serializers.CharField(default='sum')
