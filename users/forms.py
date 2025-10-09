from django import forms
from django.contrib.auth import get_user_model

from .models import PatientProfile
from labs.models import Laboratory


CustomUser = get_user_model()


class PatientRegistrationForm(forms.ModelForm):
    # Patient profile fields
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    phone_number = forms.CharField(max_length=30)
    gender = forms.ChoiceField(choices=PatientProfile.Genders.choices)
    address_line = forms.CharField(max_length=255)
    city = forms.CharField(max_length=100)
    district = forms.CharField(max_length=100)
    state = forms.CharField(max_length=100)
    pincode = forms.CharField(max_length=6)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = [
            "email",
            "first_name",
            "middle_name",
            "last_name",
            "password",
        ]


class LabRegistrationForm(forms.ModelForm):
    # Laboratory fields
    lab_name = forms.CharField(max_length=255)
    lab_address_line = forms.CharField(max_length=255)
    city = forms.CharField(max_length=100)
    district = forms.CharField(max_length=100)
    state = forms.CharField(max_length=100)
    pincode = forms.CharField(max_length=6)
    phone_number = forms.CharField(max_length=30, required=False)
    license_document = forms.FileField(required=False)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ["email", "first_name", "middle_name", "last_name", "password"]


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)


class PatientProfileForm(forms.ModelForm):
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    class Meta:
        model = PatientProfile
        fields = [
            "date_of_birth",
            "phone_number",
            "gender",
            "address_line",
            "city",
            "district",
            "state",
            "pincode",
        ]


class LaboratoryProfileForm(forms.ModelForm):

    class Meta:
        model = Laboratory
        fields = [
            "name",
            "address_line",
            "city",
            "district",
            "state",
            "pincode",
            "phone_number",
            "license_document",
            "offers_home_collection",
        ]


