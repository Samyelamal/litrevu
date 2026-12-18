from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Ticket(models.Model):
    """Demande de critique sur un livre ou un article."""

    title = models.CharField(max_length=128)
    description = models.TextField(max_length=2048, blank=True)
    user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    image = models.ImageField(null=True, blank=True, upload_to='tickets/')
    time_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Review(models.Model):
    """Critique publiée en réponse à un ticket."""

    ticket = models.ForeignKey(to=Ticket, on_delete=models.CASCADE)
    # Note de 0 à 5 ; le max_length du schéma est ignoré par Django sur un entier.
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )
    user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    headline = models.CharField(max_length=128)
    body = models.TextField(max_length=8192, blank=True)
    time_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.headline


class UserFollows(models.Model):
    """Abonnement d'un utilisateur à un autre."""

    # user.following : les abonnements de l'utilisateur
    user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='following',
    )
    # user.followed_by : ses abonnés
    followed_user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='followed_by',
    )

    class Meta:
        unique_together = ('user', 'followed_user')

    def __str__(self):
        return f'{self.user} suit {self.followed_user}'


class UserBlocks(models.Model):
    """Blocage d'un utilisateur par un autre."""

    user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blocking',
    )
    blocked_user = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blocked_by',
    )

    class Meta:
        unique_together = ('user', 'blocked_user')

    def __str__(self):
        return f'{self.user} bloque {self.blocked_user}'
