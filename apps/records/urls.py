from django.urls import path
from . import views

urlpatterns = [
    path('records/', views.FinancialRecordListCreateView.as_view(), name='record-list'),
    path('records/<int:pk>/', views.FinancialRecordDetailView.as_view(), name='record-detail'),
]
