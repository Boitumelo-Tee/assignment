from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.role_based_login, name='role_based_login'),
    path('logout/', views.logout_view, name='logout'),
]