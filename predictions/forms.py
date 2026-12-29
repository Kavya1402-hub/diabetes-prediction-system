from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class SignupForm(UserCreationForm):
    name = forms.CharField(label="Patient name", max_length=100)
    email = forms.EmailField(max_length=150)

    class Meta:
        model = User
        fields = ["email"]

    field_order = ["name", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        self.instance.username = email
        return email

def num(label, lo, hi, cls=forms.FloatField, required=True):
    return cls(label=label, min_value=lo, max_value=hi, required=required)

class TestForm(forms.Form):
    pregnancies = num("Pregnancies (0 if not applicable)", 0, 20, forms.IntegerField)
    glucose = num("Glucose, 2-hour test (mg/dL)", 40, 300)
    blood_pressure = num("Diastolic blood pressure (mm Hg)", 30, 140)
    skin_thickness = num("Triceps skin fold (mm), optional", 5, 100, required=False)
    insulin = num("2-hour insulin (µU/mL), optional", 10, 900, required=False)
    bmi = num("BMI (kg/m²)", 10, 70)
    pedigree = num("Diabetes pedigree function", 0, 2.5)
    age = num("Age (years, 21 or over)", 21, 100, forms.IntegerField)
