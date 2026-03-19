import re
from rest_framework import serializers
from .models import UserData

class UserDataSerializer(serializers.ModelSerializer):
    name = serializers.CharField(trim_whitespace=False)
    city=serializers.CharField(trim_whitespace=False)
    status = serializers.BooleanField(required=False, default=True)
    class Meta:
        model = UserData
        fields = '__all__'

    def validate_text(self, value, field_name):
        if value != value.strip():
            raise serializers.ValidationError(
                f"{field_name} should not have leading or trailing spaces"
            )

        if re.search(r'\s{2,}', value):
            raise serializers.ValidationError(
                f"{field_name} should not contain multiple spaces between words"
            )

        return value

    def validate_name(self, value):
        value = self.validate_text(value, "Name")
        instance = self.instance
        if UserData.objects.filter(name__iexact=value)\
            .exclude(id=instance.id if instance else None)\
            .exists():
            raise serializers.ValidationError(
                "This name is already registered"
            )

        return value

    def validate_city(self, value):
        return self.validate_text(value, "City")

    def validate_mobile_number(self, value):
        value_str = str(value)

        if not value_str.isdigit() or len(value_str) != 10:
            raise serializers.ValidationError(
                "Mobile number must be exactly 10 digits"
            )

        if value_str[0] not in ['6', '7', '8', '9']:
            raise serializers.ValidationError(
                "Mobile number must start with 6, 7, 8, or 9"
            )
        return value
    '''def validate_custom_form_data(self, value):
      if not isinstance(value, dict):
        raise serializers.ValidationError("custom_form_data must be a JSON object")
      return value'''

