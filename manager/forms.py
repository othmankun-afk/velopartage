from django import forms
from .models import Velo, Station, Intervention


class VeloForm(forms.ModelForm):
    class Meta:
        model = Velo
        fields = ['identifiant', 'type_velo', 'batterie_pourcent', 'station', 'statut']
        widgets = {
            'identifiant': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: VLB-001',
            }),
            'type_velo': forms.Select(attrs={
                'class': 'form-select',
            }),
            'batterie_pourcent': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 100,
            }),
            'station': forms.Select(attrs={
                'class': 'form-select',
            }),
            'statut': forms.Select(attrs={
                'class': 'form-select',
            }),
        }
        labels = {
            'identifiant': 'Numéro de série',
            'type_velo': 'Type de vélo',
            'batterie_pourcent': 'Niveau de batterie (%)',
            'station': 'Station assignée',
            'statut': 'Statut',
        }


class StationForm(forms.ModelForm):
    class Meta:
        model = Station
        fields = ['nom_station', 'quartier', 'adresse', 'capacite_bornes', 'latitude', 'longitude']
        widgets = {
            'nom_station': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Station Belleville',
            }),
            'quartier': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Belleville',
            }),
            'adresse': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: 12 Rue de Belleville',
            }),
            'capacite_bornes': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Ex: 20',
            }),
            'latitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
            }),
            'longitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
            }),
        }
        labels = {
            'nom_station': 'Nom de la station',
            'quartier': 'Quartier',
            'adresse': 'Adresse',
            'capacite_bornes': 'Capacité (bornes)',
            'latitude': 'Latitude',
            'longitude': 'Longitude',
        }


class InterventionForm(forms.ModelForm):
    class Meta:
        model = Intervention
        fields = ['velo', 'description_panne', 'date_reparation']
        widgets = {
            'velo': forms.Select(attrs={
                'class': 'form-select',
            }),
            'description_panne': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Décrivez la panne...',
            }),
            'date_reparation': forms.DateTimeInput(
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local',
                },
                format='%Y-%m-%dT%H:%M'
            ),
        }
        labels = {
            'velo': 'Vélo concerné',
            'description_panne': 'Description de la panne',
            'date_reparation': 'Date de réparation',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date_reparation'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M']


from django.contrib.auth.models import User

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name', 'is_staff']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user

class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
