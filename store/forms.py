from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, SocksProduct, Category

class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'password1', 'password2')

class SocksProductForm(forms.ModelForm):
    class Meta:
        model = SocksProduct
        fields = ('name', 'description', 'price', 'quantity', 'socks_type', 'category', 'image')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Подробное описание товара...'}),
            'name': forms.TextInput(attrs={'placeholder': 'Название товара...'}),
        }

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'description')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Описание категории...'}),
        }