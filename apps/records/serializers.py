from rest_framework import serializers
from .models import FinancialRecord


class FinancialRecordSerializer(serializers.ModelSerializer):
    created_by_email = serializers.EmailField(source='created_by.email', read_only=True)

    class Meta:
        model = FinancialRecord
        fields = [
            'id', 'amount', 'type', 'category', 'date',
            'notes', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by_email', 'created_at', 'updated_at']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_type(self, value):
        valid = [t[0] for t in FinancialRecord.Type.choices]
        if value not in valid:
            raise serializers.ValidationError(f"Type must be one of: {valid}")
        return value

    def create(self, validated_data):
        # Automatically attach the logged-in user
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user
        return super().create(validated_data)


class FinancialRecordUpdateSerializer(serializers.ModelSerializer):
    """For partial updates - all fields optional."""
    class Meta:
        model = FinancialRecord
        fields = ['amount', 'type', 'category', 'date', 'notes']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value
