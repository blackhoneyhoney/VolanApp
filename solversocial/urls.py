from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
    path('api/auth/', include('users.urls')),
    path('login/', TemplateView.as_view(template_name='users/login.html'), name='login-page'),
    path('profile/', TemplateView.as_view(template_name='users/profile.html'), name='profile-page'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)