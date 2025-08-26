from rest_framework import serializers
from .models import User, DoctorProfile, PatientProfile

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','email','username','role','is_active']

class DoctorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = DoctorProfile
        fields = ['id','user','full_name','specialization']

class PatientProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = PatientProfile
        fields = ['id','user','full_name','age']



class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "email", "username", "password", "role"]

    def create(self, validated_data):
        role = validated_data.get("role", User.Roles.PATIENT)
        user = User.objects.create_user(
            email=validated_data["email"],
            username=validated_data.get("username"),
            password=validated_data["password"],
            role=role
        )
        # auto-create profile
        if role == User.Roles.DOCTOR:
            DoctorProfile.objects.create(user=user, full_name=user.username or "")
        elif role == User.Roles.PATIENT:
            PatientProfile.objects.create(user=user, full_name=user.username or "")
        return user
