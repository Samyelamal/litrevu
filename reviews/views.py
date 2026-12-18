from itertools import chain

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import CharField, Value
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from reviews.forms import FollowForm, ReviewForm, TicketForm
from reviews.models import Review, Ticket, UserFollows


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
        Ticket.objects.filter(user=request.user),
        Review.objects.filter(user=request.user),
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
    """Publie une critique en réponse à un ticket."""
    ticket = get_object_or_404(Ticket, id=ticket_id)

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
    context = {'form': form, 'following': following, 'followers': followers}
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
