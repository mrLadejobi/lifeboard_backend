from django.urls import path
from . import views

urlpatterns = [
    path('messages/', views.message_board, name='message-board'),
    path('messages/<int:message_id>/reply/', views.post_reply, name='post_reply'),
    path('messages/<int:message_id>/hug/', views.toggle_hug, name='toggle-hug'),
]