from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from reviews.forms import TicketForm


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
