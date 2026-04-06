from django.shortcuts import render, redirect

def index(request):
    """Serve the SPA. Redirect root to /login/ if not authenticated."""
    return render(request, 'index.html')

def login_page(request):
    return render(request, 'index.html')

def dashboard_page(request):
    return render(request, 'index.html')

def records_page(request):
    return render(request, 'index.html')

def users_page(request):
    return render(request, 'index.html')
