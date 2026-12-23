from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, TherapistProfile
from email_validator import validate_email, EmailNotValidError
from datetime import date
from community.models import SupportGroup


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
        domain_typos = {
            "gmial.com": "gmail.com",
            "gmai.com": "gmail.com",
            "gamil.com": "gmail.com",
            "gmail.con": "gmail.com",
            "yaho.com": "yahoo.com",
            "yahoo.con": "yahoo.com",
            "hotmial.com": "hotmail.com",
            "hotmail.con": "hotmail.com",
            "outlok.com": "outlook.com",
            "outlook.con": "outlook.com"
        }
        domain = email.rsplit("@", 1)[-1]
        if domain in domain_typos:
            raise serializers.ValidationError(
                f"Did you mean {domain_typos[domain]}?"
            )
        
        try:
            result = validate_email(email, check_deliverability=True)
            email = result.normalized.lower()

        except EmailNotValidError:
            raise serializers.ValidationError("Enter a valid email address with a valid email domain.")

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("An account with this email address already exists.")

        return email

    def validate_first_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("First name is required.")
        return value

    def validate_last_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Last name is required.")
        return value

    def validate_phone_number(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Phone number is required.")
        
        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError("Phone number must contain exactly 10 digits.")

        if not value.startswith(("07", "01")):
            raise serializers.ValidationError("Phone number must start with 07 or 01.")

        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("This phone number is already registered.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "The passwords don't match."}
            )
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
            raise serializers.ValidationError(
                {"refresh": "Invalid or already blacklisted refresh token."}
            )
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

    def validate_date_of_birth(self, value):
        if value is None:
            return value

        today = date.today()
        if value > today:
            raise serializers.ValidationError("Date of birth cannot be in the future.")

        oldest_allowed_date = today.replace(year=today.year - 120)
        if value < oldest_allowed_date:
            raise serializers.ValidationError("Age cannot exceed 120 years.")
        
        return value

    def validate_phone_number(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Phone number is required.")

        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError("Phone number must contain exactly 10 digits.")

        if not value.startswith(("07", "01")):
            raise serializers.ValidationError("Phone number must start with 07 or 01.")

        existing_user = User.objects.filter(phone_number=value)
        if self.instance:
            existing_user = existing_user.exclude(pk=self.instance.pk)

        if existing_user.exists():
            raise serializers.ValidationError("This phone number is already registered.")
        return value


class PublicUserProfileSerializer(serializers.ModelSerializer):
    groups_joined_count = serializers.SerializerMethodField()
    groups_created_count = serializers.SerializerMethodField()
    posts_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    groups = serializers.SerializerMethodField()
    recent_posts = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "role",
            "profile_picture",
            "bio",
            "location",
            "interests",
            "created_at",
            "groups_joined_count",
            "groups_created_count",
            "posts_count",
            "comments_count",
            "groups",
            "recent_posts"
        ]
        read_only_fields = fields

    def get_groups_joined_count(self, obj):
        return obj.group_memberships.filter(
            status="APPROVED",
            group__is_private=False,
            group__is_active=True
        ).count()

    def get_groups_created_count(self, obj):
        return SupportGroup.objects.filter(
            created_by=obj,
            is_private=False,
            is_active=True
        ).count()

    def get_posts_count(self, obj):
        return obj.support_group_posts.filter(
            is_hidden=False,
            group__is_private=False,
            group__is_active=True
        ).count()

    def get_comments_count(self, obj):
        return obj.support_group_comments.filter(
            is_hidden=False,
            post__is_hidden=False,
            post__group__is_private=False,
            post__group__is_active=True
        ).count()

    def get_groups(self, obj):
        memberships = obj.group_memberships.filter(
            status="APPROVED",
            group__is_private=False,
            group__is_active=True
        ).select_related("group").order_by("-joined_at")

        return [
            {
                "id": membership.group.id,
                "name": membership.group.name,
                "description": membership.group.description,
                "role": membership.role,
                "joined_at": membership.joined_at,
                "is_creator": membership.group.created_by_id == obj.id
            }
            for membership in memberships
        ]

    def get_recent_posts(self, obj):
        posts = obj.support_group_posts.filter(
            is_hidden=False,
            group__is_private=False,
            group__is_active=True
        ).select_related(
            "group"
        ).order_by("-created_at")[:5]

        return [
            {
                "id": post.id,
                "content": post.content,
                "group_id": post.group_id,
                "group_name": post.group.name,
                "created_at": post.created_at
            }
            for post in posts
        ]


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"}
    )
    new_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={"input_type": "password"}
    )

    def validate_current_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({
                "password_confirm": "The passwords don't match."
            })
        
        if attrs["current_password"] == attrs["new_password"]:
            raise serializers.ValidationError({
                "new_password": "Choose a different password."
            })

        try:
            validate_password(
                attrs["new_password"],
                user=self.context["request"].user
            )
        except ValidationError as error:
            raise serializers.ValidationError({
                "new_password": list(error.messages)
            })
        
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password"])
        return user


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
