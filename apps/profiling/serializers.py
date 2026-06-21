from rest_framework import serializers
from .models import ColumnProfile

class ColumnProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ColumnProfile
        fields = '__all__'

class ColumnConfirmSerializer(serializers.Serializer):
    column_name = serializers.CharField()
    user_confirmed_type = serializers.CharField()
    is_important = serializers.BooleanField(default=False)
    exclude_from_analysis = serializers.BooleanField(default=False)

class BulkColumnConfirmSerializer(serializers.Serializer):
    columns = ColumnConfirmSerializer(many=True)
