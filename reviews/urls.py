from django.urls import path

from reviews import views

urlpatterns = [
    path('flux/', views.flux, name='flux'),
    path('tickets/create/', views.ticket_create, name='ticket_create'),
    path('tickets/<int:ticket_id>/update/', views.ticket_update, name='ticket_update'),
    path('tickets/<int:ticket_id>/delete/', views.ticket_delete, name='ticket_delete'),
    path('tickets/<int:ticket_id>/review/', views.review_create, name='review_create'),
    path('reviews/create/', views.ticket_and_review_create, name='ticket_and_review_create'),
]
