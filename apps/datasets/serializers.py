from rest_framework import serializers
from .models import Dataset, AnalysisSession

class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = '__all__'
        read_only_fields = (
            'user',
            'file_name',
            'file_type',
            'file_size',
            'row_count',
            'column_count',
            'cleaned_file',
            'is_original_deleted',
            'is_deleted',
            'created_at',
            'updated_at',
        )

class AnalysisSessionSerializer(serializers.ModelSerializer):
    dataset = DatasetSerializer(read_only=True)

    class Meta:
        model = AnalysisSession
        fields = '__all__'
        read_only_fields = ('user', 'dataset')
