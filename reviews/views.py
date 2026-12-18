from itertools import chain

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import CharField, Q, Value
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from reviews.forms import FollowForm, ReviewForm, TicketForm
from reviews.models import Review, Ticket, UserBlocks, UserFollows

User = get_user_model()


def get_blocked_user_ids(user):
    """Renvoie les utilisateurs bloqués par l'utilisateur ou qui l'ont bloqué."""
    blocking = UserBlocks.objects.filter(user=user).values_list('blocked_user', flat=True)
    blocked_by = UserBlocks.objects.filter(blocked_user=user).values_list('user', flat=True)
    return set(blocking) | set(blocked_by)


def get_users_viewable_tickets(user):
    """Tickets de l'utilisateur et des personnes qu'il suit, hors utilisateurs bloqués."""
    followed_ids = user.following.values_list('followed_user', flat=True)
    return (
        Ticket.objects.filter(Q(user=user) | Q(user__in=followed_ids))
        .exclude(user__in=get_blocked_user_ids(user))
        .select_related('user')
    )


def get_users_viewable_reviews(user):
    """Critiques de l'utilisateur, des personnes qu'il suit et celles reçues sur ses tickets."""
    followed_ids = user.following.values_list('followed_user', flat=True)
    blocked_ids = get_blocked_user_ids(user)
    return (
        Review.objects.filter(
            Q(user=user) | Q(user__in=followed_ids) | Q(ticket__user=user)
        )
        .exclude(user__in=blocked_ids)
        .exclude(ticket__user__in=blocked_ids)
        .select_related('user')
    )


def combine_posts(tickets, reviews):
    """Réunit tickets et critiques dans une liste triée du plus récent au plus ancien."""
    tickets = tickets.annotate(content_type=Value('TICKET', CharField()))
    reviews = reviews.select_related('ticket__user').annotate(
        content_type=Value('REVIEW', CharField())
    )
    return sorted(
        chain(tickets, reviews),
        key=lambda post: post.time_created,
        reverse=True,
    )


@login_required
def flux(request):
    """Affiche le flux de l'utilisateur connecté."""
    posts = combine_posts(
        get_users_viewable_tickets(request.user),
        get_users_viewable_reviews(request.user),
    )
    return render(request, 'flux.html', {'posts': posts})


@login_required
def posts(request):
    """Affiche les tickets et critiques publiés par l'utilisateur connecté."""
    user_posts = combine_posts(
        Ticket.objects.filter(user=request.user),
        Review.objects.filter(user=request.user),
    )
    return render(request, 'reviews/posts.html', {'posts': user_posts})


@login_required
def ticket_create(request):
    """Crée un ticket pour demander une critique."""
    if request.method == 'POST':
        form = TicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
            messages.success(request, 'Votre ticket a été publié.')
            return redirect('flux')
    else:
        form = TicketForm()

    context = {'form': form, 'page_title': 'Créer un ticket'}
    return render(request, 'reviews/ticket_form.html', context)


@login_required
def ticket_update(request, ticket_id):
    """Modifie un ticket appartenant à l'utilisateur connecté."""
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)

    if request.method == 'POST':
        form = TicketForm(request.POST, request.FILES, instance=ticket)
        if form.is_valid():
            form.save()
            messages.success(request, 'Votre ticket a été modifié.')
            return redirect('posts')
    else:
        form = TicketForm(instance=ticket)

    context = {'form': form, 'page_title': 'Modifier votre ticket', 'ticket': ticket}
    return render(request, 'reviews/ticket_form.html', context)


@login_required
def ticket_delete(request, ticket_id):
    """Supprime un ticket de l'utilisateur connecté après confirmation."""
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)

    if request.method == 'POST':
        if ticket.image:
            ticket.image.delete(save=False)
        ticket.delete()
        messages.success(request, 'Votre ticket a été supprimé.')
        return redirect('posts')

    return render(request, 'reviews/ticket_confirm_delete.html', {'ticket': ticket})


@login_required
def review_create(request, ticket_id):
    """Publie une critique en réponse à un ticket visible dans le flux."""
    ticket = get_object_or_404(get_users_viewable_tickets(request.user), id=ticket_id)

    # Un ticket ne peut recevoir qu'une seule critique.
    if ticket.review_set.exists():
        messages.error(request, 'Ce ticket a déjà reçu une critique.')
        return redirect('flux')

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.ticket = ticket
            review.user = request.user
            review.save()
            messages.success(request, 'Votre critique a été publiée.')
            return redirect('flux')
    else:
        form = ReviewForm()

    context = {'form': form, 'ticket': ticket, 'page_title': 'Créer une critique'}
    return render(request, 'reviews/review_form.html', context)


@login_required
def review_update(request, review_id):
    """Modifie une critique appartenant à l'utilisateur connecté."""
    review = get_object_or_404(Review, id=review_id, user=request.user)

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Votre critique a été modifiée.')
            return redirect('posts')
    else:
        form = ReviewForm(instance=review)

    context = {'form': form, 'ticket': review.ticket, 'page_title': 'Modifier votre critique'}
    return render(request, 'reviews/review_form.html', context)


@login_required
def review_delete(request, review_id):
    """Supprime une critique de l'utilisateur connecté après confirmation."""
    review = get_object_or_404(Review, id=review_id, user=request.user)

    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Votre critique a été supprimée.')
        return redirect('posts')

    return render(request, 'reviews/review_confirm_delete.html', {'review': review})


@login_required
def ticket_and_review_create(request):
    """Crée un ticket et sa critique en une seule étape."""
    if request.method == 'POST':
        ticket_form = TicketForm(request.POST, request.FILES)
        review_form = ReviewForm(request.POST)
        # Les deux formulaires sont validés pour afficher toutes les erreurs.
        ticket_valid = ticket_form.is_valid()
        review_valid = review_form.is_valid()
        if ticket_valid and review_valid:
            with transaction.atomic():
                ticket = ticket_form.save(commit=False)
                ticket.user = request.user
                ticket.save()
                review = review_form.save(commit=False)
                review.ticket = ticket
                review.user = request.user
                review.save()
            messages.success(request, 'Votre critique a été publiée.')
            return redirect('flux')
    else:
        ticket_form = TicketForm()
        review_form = ReviewForm()

    context = {'ticket_form': ticket_form, 'review_form': review_form}
    return render(request, 'reviews/ticket_review_form.html', context)


@login_required
def subscriptions(request):
    """Affiche les abonnements et abonnés, et permet de suivre un utilisateur."""
    if request.method == 'POST':
        form = FollowForm(request.POST, user=request.user)
        if form.is_valid():
            UserFollows.objects.create(user=request.user, followed_user=form.followed_user)
            messages.success(request, f'Vous suivez maintenant {form.followed_user.username}.')
            return redirect('subscriptions')
    else:
        form = FollowForm(user=request.user)

    following = (
        request.user.following.select_related('followed_user')
        .order_by('followed_user__username')
    )
    followers = request.user.followed_by.select_related('user').order_by('user__username')
    blocked = (
        request.user.blocking.select_related('blocked_user')
        .order_by('blocked_user__username')
    )
    context = {
        'form': form,
        'following': following,
        'followers': followers,
        'blocked': blocked,
    }
    return render(request, 'reviews/subscriptions.html', context)


@login_required
@require_POST
def unfollow(request, follow_id):
    """Arrête de suivre un utilisateur."""
    follow = get_object_or_404(UserFollows, id=follow_id, user=request.user)
    username = follow.followed_user.username
    follow.delete()
    messages.success(request, f'Vous ne suivez plus {username}.')
    return redirect('subscriptions')


@login_required
@require_POST
def block_user(request, user_id):
    """Bloque un utilisateur et supprime les abonnements dans les deux sens."""
    blocked_user = get_object_or_404(User, id=user_id)
    if blocked_user == request.user:
        messages.error(request, 'Vous ne pouvez pas vous bloquer vous-même.')
        return redirect('subscriptions')

    with transaction.atomic():
        UserBlocks.objects.get_or_create(user=request.user, blocked_user=blocked_user)
        UserFollows.objects.filter(
            Q(user=request.user, followed_user=blocked_user)
            | Q(user=blocked_user, followed_user=request.user)
        ).delete()
    messages.success(request, f'{blocked_user.username} est bloqué.')
    return redirect('subscriptions')


@login_required
@require_POST
def unblock_user(request, block_id):
    """Débloque un utilisateur."""
    block = get_object_or_404(UserBlocks, id=block_id, user=request.user)
    username = block.blocked_user.username
    block.delete()
    messages.success(request, f'{username} est débloqué.')
    return redirect('subscriptions')
