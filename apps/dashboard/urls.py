from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/summary/', views.DashboardSummaryView.as_view(), name='dashboard-summary'),
    path('dashboard/by-category/', views.CategorySummaryView.as_view(), name='dashboard-category'),
    path('dashboard/trends/monthly/', views.MonthlyTrendView.as_view(), name='dashboard-monthly'),
    path('dashboard/trends/weekly/', views.WeeklyTrendView.as_view(), name='dashboard-weekly'),
    path('dashboard/recent/', views.RecentActivityView.as_view(), name='dashboard-recent'),
]
