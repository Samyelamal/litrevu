from django import forms

from reviews.models import Ticket


class TicketForm(forms.ModelForm):
    """Formulaire de création et de modification d'un ticket."""

    class Meta:
        model = Ticket
        fields = ('title', 'description', 'image')
        labels = {
            'title': 'Titre',
            'description': 'Description',
            'image': 'Image',
        }
