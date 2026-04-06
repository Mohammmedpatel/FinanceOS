from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth, TruncWeek
from apps.records.models import FinancialRecord
from apps.users.permissions import IsAnalystOrAbove


class DashboardSummaryView(APIView):
    """
    GET /dashboard/summary/
    Returns total income, total expenses, and net balance.
    Access: Analyst, Admin
    """
    permission_classes = [IsAnalystOrAbove]

    def get(self, request):
        records = FinancialRecord.objects.all()

        totals = records.aggregate(
            total_income=Sum('amount', filter=Q(type='income')),
            total_expenses=Sum('amount', filter=Q(type='expense')),
            total_records=Count('id'),
        )

        total_income = totals['total_income'] or 0
        total_expenses = totals['total_expenses'] or 0

        return Response({
            'total_income': total_income,
            'total_expenses': total_expenses,
            'net_balance': total_income - total_expenses,
            'total_records': totals['total_records'],
        })


class CategorySummaryView(APIView):
    """
    GET /dashboard/by-category/
    Returns totals broken down by category.
    Access: Analyst, Admin
    """
    permission_classes = [IsAnalystOrAbove]

    def get(self, request):
        records = FinancialRecord.objects.all()

        # Filter by type if provided
        record_type = request.query_params.get('type')
        if record_type in ['income', 'expense']:
            records = records.filter(type=record_type)

        by_category = (
            records
            .values('category', 'type')
            .annotate(total=Sum('amount'), count=Count('id'))
            .order_by('-total')
        )

        return Response({'results': list(by_category)})


class MonthlyTrendView(APIView):
    """
    GET /dashboard/trends/monthly/
    Returns income and expense totals grouped by month.
    Access: Analyst, Admin
    """
    permission_classes = [IsAnalystOrAbove]

    def get(self, request):
        records = FinancialRecord.objects.all()

        monthly = (
            records
            .annotate(month=TruncMonth('date'))
            .values('month', 'type')
            .annotate(total=Sum('amount'), count=Count('id'))
            .order_by('month')
        )

        # Restructure into {month: {income: X, expense: Y}}
        trends = {}
        for row in monthly:
            month_str = row['month'].strftime('%Y-%m')
            if month_str not in trends:
                trends[month_str] = {'month': month_str, 'income': 0, 'expense': 0, 'net': 0}
            trends[month_str][row['type']] = float(row['total'])

        # Calculate net per month
        for month_data in trends.values():
            month_data['net'] = month_data['income'] - month_data['expense']

        return Response({'results': sorted(trends.values(), key=lambda x: x['month'])})


class WeeklyTrendView(APIView):
    """
    GET /dashboard/trends/weekly/
    Returns income and expense totals grouped by week.
    Access: Analyst, Admin
    """
    permission_classes = [IsAnalystOrAbove]

    def get(self, request):
        records = FinancialRecord.objects.all()

        weekly = (
            records
            .annotate(week=TruncWeek('date'))
            .values('week', 'type')
            .annotate(total=Sum('amount'))
            .order_by('week')
        )

        trends = {}
        for row in weekly:
            week_str = row['week'].strftime('%Y-%m-%d')
            if week_str not in trends:
                trends[week_str] = {'week_start': week_str, 'income': 0, 'expense': 0}
            trends[week_str][row['type']] = float(row['total'])

        return Response({'results': sorted(trends.values(), key=lambda x: x['week_start'])})


class RecentActivityView(APIView):
    """
    GET /dashboard/recent/?limit=10
    Returns the most recent N financial records.
    Access: Analyst, Admin
    """
    permission_classes = [IsAnalystOrAbove]

    def get(self, request):
        limit = int(request.query_params.get('limit', 10))
        limit = min(limit, 50)  # cap at 50

        from apps.records.serializers import FinancialRecordSerializer
        records = FinancialRecord.objects.all()[:limit]
        serializer = FinancialRecordSerializer(records, many=True)
        return Response({'results': serializer.data})
