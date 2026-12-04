from django import forms

from reviews.models import Review, Ticket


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


class ReviewForm(forms.ModelForm):
    """Formulaire de création et de modification d'une critique."""

    rating = forms.TypedChoiceField(
        label='Note',
        choices=[(note, str(note)) for note in range(6)],
        coerce=int,
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Review
        fields = ('headline', 'rating', 'body')
        labels = {
            'headline': 'Titre',
            'body': 'Commentaire',
        }
