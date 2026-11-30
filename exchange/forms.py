from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Book, BorrowRequest, Profile

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "isbn", "edition", "copies", "status", "description"]
        widgets = {"isbn": forms.TextInput(attrs={"pattern": r"[0-9Xx\- ]{10,17}", "placeholder": "978-0-13-468599-1"}),
                   "edition": forms.NumberInput(attrs={"min": 1, "max": 50}),
                   "copies": forms.NumberInput(attrs={"min": 1, "max": 20})}
    def clean_title(self):
        v = self.cleaned_data["title"].strip()
        if not v: raise forms.ValidationError("Title cannot be blank.")
        return v
    def clean_author(self):
        v = self.cleaned_data["author"].strip()
        if not v: raise forms.ValidationError("Author cannot be blank.")
        return v

class RequestForm(forms.ModelForm):
    class Meta:
        model = BorrowRequest
        fields = ["message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3, "maxlength": 500})}
    def clean_message(self):
        v = self.cleaned_data["message"].strip()
        if len(v) < 10: raise forms.ValidationError("Please write at least 10 characters.")
        return v

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    avatar = forms.ImageField(required=False)
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
    def clean_avatar(self):
        f = self.cleaned_data.get("avatar")
        if f:
            from .validators import validate_avatar
            validate_avatar(f)
        return f
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            Profile.objects.create(user=user, avatar=self.cleaned_data.get("avatar") or "")
        return user

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar"]
