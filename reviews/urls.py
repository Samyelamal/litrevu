from django.urls import path

from reviews import views

urlpatterns = [
    path('flux/', views.flux, name='flux'),
    path('posts/', views.posts, name='posts'),
    path('subscriptions/', views.subscriptions, name='subscriptions'),
    path('subscriptions/<int:follow_id>/delete/', views.unfollow, name='unfollow'),
    path('users/<int:user_id>/block/', views.block_user, name='block_user'),
    path('blocks/<int:block_id>/delete/', views.unblock_user, name='unblock_user'),
    path('tickets/create/', views.ticket_create, name='ticket_create'),
    path('tickets/<int:ticket_id>/update/', views.ticket_update, name='ticket_update'),
    path('tickets/<int:ticket_id>/delete/', views.ticket_delete, name='ticket_delete'),
    path('tickets/<int:ticket_id>/review/', views.review_create, name='review_create'),
    path('reviews/create/', views.ticket_and_review_create, name='ticket_and_review_create'),
    path('reviews/<int:review_id>/update/', views.review_update, name='review_update'),
    path('reviews/<int:review_id>/delete/', views.review_delete, name='review_delete'),
]
