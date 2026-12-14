from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, TherapistProfile


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={"input_type": "password"}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"}
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "password",
            "password_confirm"
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Account with the email already exists.")

        return email

    def validate_phone_number(self, value):
        if value and (not value.isdigit() or len(value) != 10):
            raise serializers.ValidationError("Enter valid phone number.")

        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "The passwords don't match."})

        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")

        return User.objects.create_user(
            password=password,
            role=User.Role.USER,
            **validated_data
        )


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    def validate(self, attrs):
        try:
            token = RefreshToken(attrs["refresh"])
            token.blacklist()
        except Exception:
            raise serializers.ValidationError({"refresh": "Invalid or already blacklisted refresh token."})

        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "profile_picture",
            "phone_number",
            "bio",
            "date_of_birth",
            "created_at"
        ]
        read_only_fields = [
            "id",
            "email",
            "role",
            "created_at",
        ]

    def validate_phone_number(self, value):
        if value and (not value.isdigit() or len(value) != 10):
            raise serializers.ValidationError("Enter valid phone number.")

        return value


class TherapistApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TherapistProfile
        fields = [
            "professional_title",
            "specialization",
            "qualifications",
            "license_number",
            "years_of_experience",
            "consultation_fee"
        ]

    def validate_license_number(self, value):
        value = value.strip()
        existing = TherapistProfile.objects.filter(license_number__iexact=value).first()
        if existing and existing != self.instance:
            raise serializers.ValidationError("The license number is already associated with another application.")

        return value

    def validate_years_of_experience(self, value):
        if value > 80:
            raise serializers.ValidationError("Enter valid no. of years of experience.")

        return value

    def validate_consultation_fee(self, value):
        if value < 0:
            raise serializers.ValidationError("Consultation fee can't be negative.")

        return value

    def create(self, validated_data):
        request = self.context["request"]

        return TherapistProfile.objects.create(user=request.user, **validated_data)
