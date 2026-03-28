from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views # 1. Import this!

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('store.urls')), 
    path('login/', auth_views.LoginView.as_view(template_name='store/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

]

# This allows your images to show up in the browser during development
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
