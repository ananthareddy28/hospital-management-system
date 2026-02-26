from django.urls import path
from . import views
from hospital import views as hospital_views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('dashboard/', hospital_views.dashboard, name='dashboard'),
]
