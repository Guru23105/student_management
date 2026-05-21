from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, UserCreationForm
from django.contrib.auth.models import User
from captcha.fields import CaptchaField

from .models import Student, StudentSubmission, StudentMarks, register_number_validator


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Username"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Password"})
    )
    captcha = CaptchaField()


class StaffPasswordResetForm(PasswordResetForm):
    def get_users(self, email):
        active_staff_users = User._default_manager.filter(
            email__iexact=email,
            is_active=True,
            is_staff=True,
        )
        return (user for user in active_staff_users if user.has_usable_password())

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email:
            users = list(self.get_users(email))
            if not users:
                raise forms.ValidationError("No staff account with that email address was found.")
        return email


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["register_number", "name", "course"]
        widgets = {
            "register_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "123456", "maxlength": "6"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "course": forms.TextInput(attrs={"class": "form-control"}),
        }


class StaffStudentCreateForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Set password"}),
        label="Password",
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Confirm password"}),
        label="Confirm Password",
    )

    class Meta:
        model = Student
        fields = ["register_number", "name", "course", "password", "confirm_password"]
        widgets = {
            "register_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "123456", "maxlength": "6"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "course": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data

    def save(self, commit=True):
        password = self.cleaned_data.pop("password")
        self.cleaned_data.pop("confirm_password", None)
        student = super().save(commit=False)

        if commit:
            username = self.cleaned_data["register_number"]
            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=self.cleaned_data["name"],
                is_staff=False,
            )
            student.user = user
            student.save()

        return student


class StudentSignupForm(UserCreationForm):
    full_name = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Full Name"})
    )
    register_number = forms.CharField(
        validators=[register_number_validator],
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "6 digit register number", "maxlength": "6"}
        ),
    )
    course = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Course"})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email"})
    )

    class Meta:
        model = User
        fields = ["username", "full_name", "register_number", "course", "email", "password1", "password2"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control", "placeholder": "Username"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Password"}
        )
        self.fields["password2"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Confirm Password"}
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["full_name"]
        user.is_staff = False
        user.is_superuser = False

        if commit:
            user.save()
            Student.objects.create(
                user=user,
                register_number=self.cleaned_data["register_number"],
                name=self.cleaned_data["full_name"],
                course=self.cleaned_data["course"],
            )

        return user

    def clean_register_number(self):
        register_number = self.cleaned_data["register_number"]

        if Student.objects.filter(register_number=register_number).exists():
            raise forms.ValidationError("This register number already exists.")

        return register_number


class StudentSubmissionForm(forms.ModelForm):
    class Meta:
        model = StudentSubmission
        fields = [
            "first_name",
            "middle_name",
            "last_name",
            "date_of_birth",
            "register_number",
            "street_address",
            "city",
            "state",
            "country",
            "zip_code",
            "email",
            "phone",
            "requested_course",
            "level",
            "language",
            "start_date",
            "comments",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "First Name"}),
            "middle_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Middle Name"}),
            "last_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Last Name"}),
            "date_of_birth": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "register_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Register Number", "maxlength": "6"}),
            "street_address": forms.TextInput(attrs={"class": "form-control", "placeholder": "Street Address"}),
            "city": forms.TextInput(attrs={"class": "form-control", "placeholder": "City"}),
            "state": forms.TextInput(attrs={"class": "form-control", "placeholder": "State / Province"}),
            "country": forms.TextInput(attrs={"class": "form-control", "placeholder": "Country"}),
            "zip_code": forms.TextInput(attrs={"class": "form-control", "placeholder": "ZIP Code"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "E-mail"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Phone Number"}),
            "requested_course": forms.TextInput(attrs={"class": "form-control", "placeholder": "Course"}),
            "level": forms.TextInput(attrs={"class": "form-control", "placeholder": "Level"}),
            "language": forms.TextInput(attrs={"class": "form-control", "placeholder": "Language"}),
            "start_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "comments": forms.Textarea(attrs={"class": "form-control", "placeholder": "Comments", "rows": 5}),
        }

    register_number = forms.CharField(
        max_length=6,
        validators=[register_number_validator],
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Register Number", "maxlength": "6"}
        ),
    )


class AddMarksForm(forms.ModelForm):
    class Meta:
        model = StudentMarks
        fields = ["english", "tamil", "maths", "science", "social"]
        labels = {
            "english": "English",
            "tamil": "Tamil",
            "maths": "Maths",
            "science": "Science",
            "social": "Social",
        }
        widgets = {
            "english": forms.NumberInput(attrs={"class": "form-control", "min": "0", "max": "100", "placeholder": "0-100"}),
            "tamil": forms.NumberInput(attrs={"class": "form-control", "min": "0", "max": "100", "placeholder": "0-100"}),
            "maths": forms.NumberInput(attrs={"class": "form-control", "min": "0", "max": "100", "placeholder": "0-100"}),
            "science": forms.NumberInput(attrs={"class": "form-control", "min": "0", "max": "100", "placeholder": "0-100"}),
            "social": forms.NumberInput(attrs={"class": "form-control", "min": "0", "max": "100", "placeholder": "0-100"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        for subject in ["english", "tamil", "maths", "science", "social"]:
            value = cleaned_data.get(subject)
            if value is None:
                self.add_error(subject, "This field is required.")
            elif value < 0 or value > 100:
                self.add_error(subject, "Enter a value between 0 and 100.")

        return cleaned_data
