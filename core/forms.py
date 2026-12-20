
from django import forms
from .models import (
    Employee,
    Department,
    Asset,
    AssetCategory,
    AssetAssignment,
    AssetService,
    AssetDamage
)



class EmployeeForm(forms.ModelForm):

    class Meta:
        model = Employee
        fields = [
            'employee_id',
            'name',
            'email',
            'phone',
            'designation',
            'department',
        ]

        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter employee email address',
            }),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')

        if not email:
            raise forms.ValidationError('Email address is required.')

        return email


class DepartmentForm(forms.ModelForm):

    class Meta:
        model = Department
        fields = [
            'name',
            'description',
        ]


class AssetCategoryForm(forms.ModelForm):

    class Meta:
        model = AssetCategory
        fields = ['name', 'description']


class AssetForm(forms.ModelForm):

    class Meta:
        model = Asset
        fields = [
            'asset_code',
            'name',
            'category',
            'asset_type',
            'serial_number',
            'purchase_date',
            'status',
            'department',
            'location',
        ]

        widgets = {
            'purchase_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        asset_type = cleaned_data.get('asset_type')
        department = cleaned_data.get('department')
        location = cleaned_data.get('location')

        if asset_type == 'Infrastructure':

            if not department:
                self.add_error(
                    'department',
                    'Department is required.'
                )

            if not location:
                self.add_error(
                    'location',
                    'Location is required.'
                )

        return cleaned_data


class AssetAssignmentForm(forms.ModelForm):

    class Meta:
        model = AssetAssignment
        fields = [
            'asset',
            'employee',
            'assigned_date',
            'remarks',
        ]

        widgets = {
            'assigned_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }


class AssetServiceForm(forms.ModelForm):

    class Meta:
        model = AssetService
        fields = [
            'asset',
            'vendor',
            'service_date',
            'service_status',
            'warranty',
            'cost',
            'description',
        ]

        widgets = {
            'service_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 3}
            ),
        }


class AssetDamageForm(forms.ModelForm):

    class Meta:
        model = AssetDamage
        fields = [
            'asset',
            'reported_date',
            'description',
            'status',
        ]

        widgets = {
            'reported_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 3}
            ),
        }
