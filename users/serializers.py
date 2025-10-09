from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from labs.models import Laboratory
from .models import PatientProfile


CustomUser = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = ("username", "email", "password", "role")

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.save()
        return user


class PatientRegistrationSerializer(serializers.Serializer):
    # User fields
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150)
    middle_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150)
    username = serializers.CharField(max_length=150)

    # PatientProfile fields
    date_of_birth = serializers.DateField()
    phone_number = serializers.CharField(max_length=30)
    gender = serializers.ChoiceField(choices=PatientProfile.Genders.choices)
    address = serializers.CharField()

    def validate_username(self, value):
        if CustomUser.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value

    def validate_email(self, value):
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    @transaction.atomic
    def create(self, validated_data):
        password = validated_data.pop("password")
        date_of_birth = validated_data.pop("date_of_birth")
        phone_number = validated_data.pop("phone_number")
        gender = validated_data.pop("gender")
        address = validated_data.pop("address")

        user = CustomUser(**validated_data)
        user.role = CustomUser.Roles.PATIENT
        user.set_password(password)
        user.save()

        PatientProfile.objects.create(
            user=user,
            date_of_birth=date_of_birth,
            phone_number=phone_number,
            gender=gender,
            address=address,
        )
        return user


class LabRegistrationSerializer(serializers.Serializer):
    # User fields
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150)
    middle_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150)
    username = serializers.CharField(max_length=150)

    # Laboratory fields
    lab_name = serializers.CharField(max_length=255)
    lab_address = serializers.CharField()
    phone_number = serializers.CharField(max_length=30, required=False, allow_blank=True)
    license_document = serializers.FileField(required=False, allow_null=True)

    def validate_username(self, value):
        if CustomUser.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value

    def validate_email(self, value):
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    @transaction.atomic
    def create(self, validated_data):
        password = validated_data.pop("password")
        lab_name = validated_data.pop("lab_name")
        lab_address = validated_data.pop("lab_address")
        license_document = validated_data.pop("license_document", None)
        phone_number = validated_data.pop("phone_number", "")

        user = CustomUser(**validated_data)
        user.role = CustomUser.Roles.LABORATORY
        user.set_password(password)
        user.save()

        Laboratory.objects.create(
            owner=user,
            name=lab_name,
            address=lab_address,
            phone_number=phone_number,
            license_document=license_document,
        )
        return user


