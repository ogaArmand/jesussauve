from django import forms
from .models import ContentItem, ContentItemDetail, VersetBiblique

class ColorInput(forms.TextInput):
    input_type = 'color'

class ContentItemForm(forms.ModelForm):
    class Meta:
        model = ContentItem
        fields = '__all__'
        widgets = {
            'couleur': ColorInput(),
        }

class ContentItemDetailForm(forms.ModelForm):
    class Meta:
        model = ContentItemDetail
        fields = '__all__'
        widgets = {
            'couleur': ColorInput(),
        }

class VersetBibliqueForm(forms.ModelForm):
    class Meta:
        model = VersetBiblique
        fields = '__all__'
        widgets = {
            'couleur': ColorInput(),
        }
