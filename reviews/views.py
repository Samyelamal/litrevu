from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from reviews.forms import TicketForm
from reviews.models import Ticket


@login_required
def flux(request):
    """Affiche le flux de l'utilisateur connecté."""
    tickets = Ticket.objects.filter(user=request.user).order_by('-time_created')
    return render(request, 'flux.html', {'tickets': tickets})


@login_required
def ticket_create(request):
    """Crée un ticket pour demander une critique."""
    if request.method == 'POST':
        form = TicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.user = request.user
            ticket.save()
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
            return redirect('flux')
    else:
        form = TicketForm(instance=ticket)

    context = {'form': form, 'page_title': 'Modifier votre ticket', 'ticket': ticket}
    return render(request, 'reviews/ticket_form.html', context)
