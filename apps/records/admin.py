from django.contrib import admin
from .models import FinancialRecord

@admin.register(FinancialRecord)
class FinancialRecordAdmin(admin.ModelAdmin):
    list_display = ['id', 'type', 'category', 'amount', 'date', 'created_by', 'deleted_at']
    list_filter = ['type', 'category']
    search_fields = ['category', 'notes']
    ordering = ['-date']
