from django import forms
from tests.models import LabTest
from labs.models import Laboratory
from .models import HomeCollection


class AppointmentBookingForm(forms.Form):
    lab = forms.ModelChoiceField(queryset=Laboratory.objects.filter(is_verified=True))
    tests = forms.ModelMultipleChoiceField(queryset=LabTest.objects.none(), widget=forms.CheckboxSelectMultiple)
    appointment_datetime = forms.DateTimeField(widget=forms.DateTimeInput(attrs={"type": "datetime-local"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # If a lab is preselected in POST, filter tests by that lab
        lab = None
        data = kwargs.get('data') or {}
        lab_id = data.get('lab')
        if lab_id:
            try:
                lab = Laboratory.objects.get(pk=lab_id, is_verified=True)
            except Laboratory.DoesNotExist:
                lab = None
        if lab is not None:
            self.fields['tests'].queryset = lab.lab_tests.filter(is_available=True)
        else:
            self.fields['tests'].queryset = LabTest.objects.filter(is_available=True)


class HomeCollectionBookingForm(forms.ModelForm):
    lab = forms.ModelChoiceField(
        queryset=Laboratory.objects.filter(is_verified=True, offers_home_collection=True),
        empty_label="Select a lab that offers home collection"
    )
    tests = forms.ModelMultipleChoiceField(
        queryset=LabTest.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        required=True
    )
    preferred_datetime = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        help_text="Select your preferred date and time for sample collection"
    )

    class Meta:
        model = HomeCollection
        fields = ['address_line', 'city', 'district', 'state', 'pincode', 'notes']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Pre-fill address from user's profile if available
        if user and hasattr(user, 'patient_profile'):
            profile = user.patient_profile
            self.fields['address_line'].initial = profile.address_line
            self.fields['city'].initial = profile.city
            self.fields['district'].initial = profile.district
            self.fields['state'].initial = profile.state
            self.fields['pincode'].initial = profile.pincode

        # If a lab is preselected in POST, filter tests by that lab
        lab = None
        data = kwargs.get('data') or {}
        lab_id = data.get('lab')
        if lab_id:
            try:
                lab = Laboratory.objects.get(pk=lab_id, is_verified=True, offers_home_collection=True)
                # Set the queryset to include tests from the selected lab
                self.fields['tests'].queryset = lab.lab_tests.filter(is_available=True)
            except (Laboratory.DoesNotExist, ValueError):
                # If lab doesn't exist or invalid ID, allow all available tests
                self.fields['tests'].queryset = LabTest.objects.filter(is_available=True)
        else:
            # If no lab selected, allow all available tests but user won't see them until lab is selected
            self.fields['tests'].queryset = LabTest.objects.filter(is_available=True)


