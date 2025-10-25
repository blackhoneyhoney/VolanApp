from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
    path('api/auth/', include('users.urls')),
    path('login/', TemplateView.as_view(template_name='users/login.html'), name='login-page'),
]
    #path('api/matching/', include('matching.urls')),
    #path('api/chat/', include('chat.urls')),
    #path('api/projects/', include('projects.urls')),
