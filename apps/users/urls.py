from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # User management
    path('users/', views.UserListView.as_view(), name='user-list'),
    path('users/me/', views.MeView.as_view(), name='user-me'),
    path('users/<int:pk>/', views.UserDetailView.as_view(), name='user-detail'),
    path('users/<int:pk>/role/', views.UpdateRoleView.as_view(), name='user-role'),
    path('users/<int:pk>/status/', views.UpdateStatusView.as_view(), name='user-status'),
]
