from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='home'),
    path('catalogue/', views.catalogue, name='catalogue'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
]