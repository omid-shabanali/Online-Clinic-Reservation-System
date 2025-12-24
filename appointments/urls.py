from django.urls import path
from .views import book_view, cancel_view

app_name = 'appointments'
urlpatterns = [
    path('', book_view, name='book'),
    path('cancel/<int:appointment_id>', cancel_view, name='cancel'),
]