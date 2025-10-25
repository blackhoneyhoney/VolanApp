from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),  # POST /api/auth/register/
    path('login/', views.login_view, name='login'),      # POST /api/auth/login/
    path('profile/', views.UserProfileView.as_view(), name='profile'),  # GET/PUT /api/auth/profile/
]