from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from . import views

def handler404(request, exception):
    # If it's an API request return JSON, otherwise serve the SPA
    if request.path.startswith('/api/'):
        return JsonResponse({'error': 'Endpoint not found.'}, status=404)
    return render_404(request)

def render_404(request):
    from django.shortcuts import render
    return render(request, 'index.html')  # Let frontend router handle it

urlpatterns = [
    # Django admin
    path('admin/', admin.site.urls),

    # ── Frontend pages (clean URLs) ──
    path('', views.index, name='home'),
    path('login/', views.login_page, name='login'),
    path('dashboard/', views.dashboard_page, name='dashboard'),
    path('records/', views.records_page, name='records'),
    path('users/', views.users_page, name='users'),

    # ── Backend API ──
    path('api/', include('apps.users.urls')),
    path('api/', include('apps.records.urls')),
    path('api/', include('apps.dashboard.urls')),

] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

handler404 = handler404
