from rest_framework import serializers
from .models import Profile


class ProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = Profile
        fields = '__all__'

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Name is required.")
        return value

    def validate_education(self, value):
        if not value.strip():
            raise serializers.ValidationError("Education is required.")
        return value

    def validate_skills(self, value):
        if not value.strip():
            raise serializers.ValidationError("Skills are required.")
        return value

    def validate_interests(self, value):
        if not value.strip():
            raise serializers.ValidationError("Interests are required.")
        return value