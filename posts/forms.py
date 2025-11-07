from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.forms import Form, EmailField, EmailInput, CharField, PasswordInput, TextInput, Textarea, ChoiceField, ModelChoiceField, Select
from .models import Profil, Publication
from django import forms



class User_form(UserCreationForm):
    password1 = CharField(
        widget = PasswordInput(attrs={
            'id': 'id_password1'
        })
    )
    password2 = CharField(
        widget=PasswordInput(attrs={
            'id': 'id_password2'
        })
    )
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
        widgets = {
            "username": TextInput(attrs={
            }),
            "email": EmailInput(attrs={
            }),
        }


class User_password_form(AuthenticationForm):
    username = forms.CharField(widget= TextInput())
    password = forms.CharField(widget= PasswordInput(attrs={
        'id': 'id_password',
        'data-target': 'id_password',
    }))
    class Meta:
        fields = ['username', 'password']
        
class user_edit_form(forms.ModelForm):
    class Meta:
        model= User
        fields = ['email', 'username']
        widgets = {
            'email': EmailInput(),
            'username': TextInput()
        }

class Profile_form(forms.ModelForm):
    class Meta:
        model = Profil
        fields = ['bio']
        widgets = {
            'bio': forms.Textarea(attrs={
                'id': 'id_bio',
                'rows': 4,
                'placeholder': 'Розкажіть про себе...'
            }),
        }

class Publicaton_form(forms.ModelForm):
    class Meta:
        model = Publication
        fields = ['text']
        widgets = {'text': forms.Textarea(attrs={
                'id': 'id_text',
                'rows': 2,
                'placeholder': 'Підпис'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.files = kwargs.pop('files', None)
        super().__init__(*args, **kwargs)