"""Commande qui remplit la base avec des données de démonstration."""

import io
import shutil
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from reviews.models import Review, Ticket, UserBlocks, UserFollows

User = get_user_model()

PASSWORD = 'LitRevu-Test-2026'

USERS = ['jean_5679', 'sarahj', 'severine123', 'paul_d', 'lea_m']

FOLLOWS = [
    ('jean_5679', 'sarahj'),
    ('jean_5679', 'severine123'),
    ('sarahj', 'jean_5679'),
    ('sarahj', 'lea_m'),
    ('severine123', 'jean_5679'),
    ('paul_d', 'sarahj'),
    ('lea_m', 'jean_5679'),
    ('lea_m', 'sarahj'),
]

BLOCKS = [('severine123', 'paul_d')]

# (auteur, titre, description, couleur de couverture ou None, il y a combien d'heures)
TICKETS = [
    (
        'jean_5679',
        'The Origin of Species - Charles Darwin',
        "Je suis à la recherche d'un avis sur ce sujet, svp, merci !",
        '#e8d9b0',
        120,
    ),
    ('sarahj', 'Une brève histoire du temps - Stephen Hawking', '', None, 100),
    ('sarahj', 'Discours de la méthode - René Descartes', '', '#c9d6c3', 90),
    (
        'severine123',
        "L'Étranger - Albert Camus",
        'Lu au lycée, je voudrais un avis plus mûr avant de le relire.',
        '#d6c2c2',
        70,
    ),
    (
        'lea_m',
        '1984 - George Orwell',
        'Est-ce que ce roman a encore quelque chose à nous dire aujourd\'hui ?',
        None,
        50,
    ),
    ('paul_d', 'Sapiens - Yuval Noah Harari', '', '#c2cfe0', 30),
    ('jean_5679', 'La relativité - Albert Einstein', '', '#dcdcdc', 20),
]

# (auteur, titre du ticket, note, titre de la critique, commentaire, il y a combien d'heures)
REVIEWS = [
    (
        'sarahj',
        'The Origin of Species - Charles Darwin',
        5,
        'Véritablement révolutionnaire',
        'Une excellente lecture et je vous recommande vivement !',
        110,
    ),
    ('sarahj', 'Discours de la méthode - René Descartes', 4, 'Excellent', 'Court, clair et toujours actuel.', 80),
    (
        'jean_5679',
        "L'Étranger - Albert Camus",
        4,
        'Plus profond à la relecture',
        'On passe à côté de beaucoup de choses la première fois.',
        60,
    ),
    (
        'jean_5679',
        'La relativité - Albert Einstein',
        5,
        'Exceptionnel',
        'Accessible même sans bagage scientifique.',
        15,
    ),
    (
        'severine123',
        '1984 - George Orwell',
        3,
        'Toujours pertinent',
        'Un peu long au milieu, mais la fin est marquante.',
        40,
    ),
]


def make_cover(title, color):
    """Crée une image de couverture simple portant le titre du livre."""
    image = Image.new('RGB', (300, 450), color)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=22)
    lines = title.replace(' - ', '\n').split('\n')
    draw.multiline_text((150, 225), '\n'.join(lines), fill='#1a1a1a', font=font, anchor='mm', align='center')
    buffer = io.BytesIO()
    image.save(buffer, format='JPEG', quality=85)
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    """Remplace le contenu de la base par un jeu de données de démonstration."""

    help = 'Supprime les données existantes et crée des utilisateurs, tickets et critiques de test.'

    def handle(self, *args, **options):
        """Efface les données et les images, puis recrée le jeu de test."""
        tickets_dir = settings.MEDIA_ROOT / 'tickets'
        if tickets_dir.exists():
            shutil.rmtree(tickets_dir)

        now = timezone.now()
        with transaction.atomic():
            User.objects.all().delete()

            User.objects.create_superuser('admin', password=PASSWORD)
            users = {name: User.objects.create_user(name, password=PASSWORD) for name in USERS}

            for follower, followed in FOLLOWS:
                UserFollows.objects.create(user=users[follower], followed_user=users[followed])
            for blocker, blocked in BLOCKS:
                UserBlocks.objects.create(user=users[blocker], blocked_user=users[blocked])

            tickets = {}
            for author, title, description, color, hours_ago in TICKETS:
                ticket = Ticket(user=users[author], title=title, description=description)
                if color:
                    filename = f'{author}-{len(tickets) + 1}.jpg'
                    ticket.image.save(filename, make_cover(title, color), save=False)
                ticket.save()
                Ticket.objects.filter(id=ticket.id).update(time_created=now - timedelta(hours=hours_ago))
                tickets[title] = ticket

            for author, ticket_title, rating, headline, body, hours_ago in REVIEWS:
                review = Review.objects.create(
                    ticket=tickets[ticket_title],
                    user=users[author],
                    rating=rating,
                    headline=headline,
                    body=body,
                )
                Review.objects.filter(id=review.id).update(time_created=now - timedelta(hours=hours_ago))

        self.stdout.write(
            self.style.SUCCESS(
                f'{User.objects.count()} utilisateurs, {Ticket.objects.count()} tickets '
                f'et {Review.objects.count()} critiques créés. Mot de passe : {PASSWORD}'
            )
        )
