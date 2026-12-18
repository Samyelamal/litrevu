from django import forms
from django.contrib.auth import get_user_model

from reviews.models import Review, Ticket, UserBlocks, UserFollows

User = get_user_model()


class TicketForm(forms.ModelForm):
    """Formulaire de création et de modification d'un ticket."""

    required_css_class = 'obligatoire'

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

    required_css_class = 'obligatoire'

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


class FollowForm(forms.Form):
    """Formulaire pour suivre un utilisateur à partir de son nom."""

    username = forms.CharField(label="Nom d'utilisateur", max_length=150)

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.followed_user = None
        self.fields['username'].widget.attrs['placeholder'] = "Nom d'utilisateur"

    def clean_username(self):
        """Vérifie que l'utilisateur existe et qu'il peut être suivi."""
        username = self.cleaned_data['username'].strip()
        try:
            followed_user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise forms.ValidationError(f"L'utilisateur « {username} » n'existe pas.")

        if followed_user == self.user:
            raise forms.ValidationError('Vous ne pouvez pas vous suivre vous-même.')
        if UserBlocks.objects.filter(user=self.user, blocked_user=followed_user).exists():
            raise forms.ValidationError(f'Vous avez bloqué {username}. Débloquez-le pour le suivre.')
        if UserBlocks.objects.filter(user=followed_user, blocked_user=self.user).exists():
            raise forms.ValidationError(f'Vous ne pouvez pas suivre {username}.')
        if UserFollows.objects.filter(user=self.user, followed_user=followed_user).exists():
            raise forms.ValidationError(f'Vous suivez déjà {username}.')

        self.followed_user = followed_user
        return username
