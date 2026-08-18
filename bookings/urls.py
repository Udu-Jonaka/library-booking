from django.urls import path
from . import views

urlpatterns = [
    path('my-books/', views.my_bookings, name='my_bookings'),
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('return/<int:booking_id>/', views.return_book, name='return_book'),
]
