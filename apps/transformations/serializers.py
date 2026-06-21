from rest_framework import serializers
from .models import TransformationOperation

class TransformationOperationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransformationOperation
        fields = '__all__'

class ApplyTransformationSerializer(serializers.Serializer):
    operation_type = serializers.CharField()
    column_name = serializers.CharField()
    params = serializers.JSONField(required=False, default=dict)
