from django import forms
from .models import Asset, Transaction

class AssetForm(forms.ModelForm):
    class Meta:
        model = Asset
        fields = ['ticker', 'name', 'exchange', 'currency', 'current_price']
        widgets = {
            'ticker': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например: AAPL.US или HSBK.KZ'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название компании'}),
            'exchange': forms.Select(attrs={'class': 'form-select'}),
            'currency': forms.Select(attrs={'class': 'form-select'}),
            'current_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
        }

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['asset', 'transaction_type', 'quantity', 'price', 'commission', 'date']
        widgets = {
            'asset': forms.Select(attrs={'class': 'form-select'}),
            'transaction_type': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'commission': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }