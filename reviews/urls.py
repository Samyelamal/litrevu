from django.urls import path

from reviews import views

urlpatterns = [
    path('tickets/create/', views.ticket_create, name='ticket_create'),
]
