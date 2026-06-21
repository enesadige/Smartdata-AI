from rest_framework import serializers
from .models import CleaningOperation

class CleaningOperationSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningOperation
        fields = '__all__'

class ApplyCleaningSerializer(serializers.Serializer):
    operation_type = serializers.CharField()
    column_name = serializers.CharField(required=False, allow_null=True)
    params = serializers.JSONField(required=False, default=dict)
