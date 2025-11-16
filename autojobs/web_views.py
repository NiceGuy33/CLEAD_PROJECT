from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from .models import Shop, Booking
from math import radians, cos, sin, asin, sqrt


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two lat/lng points."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    return 6371 * c


def homepage(request):
    """Homepage with featured shops and search."""
    shops = Shop.objects.all()[:6]
    context = {'shops': shops, 'user': request.user}
    return render(request, 'autojobs/homepage.html', context)


@require_http_methods(['GET', 'POST'])
def login_view(request):
    """Handle user login."""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('homepage')
        else:
            return render(request, 'autojobs/login.html', {'error': 'Invalid credentials'})
    return render(request, 'autojobs/login.html')


@require_http_methods(['GET', 'POST'])
def signup_view(request):
    """Handle user registration."""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        if password != password_confirm:
            return render(request, 'autojobs/signup.html', {'error': 'Passwords do not match'})
        
        if User.objects.filter(username=username).exists():
            return render(request, 'autojobs/signup.html', {'error': 'Username already taken'})
        
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect('homepage')
    
    return render(request, 'autojobs/signup.html')


@login_required(login_url='login')
def logout_view(request):
    """Handle user logout."""
    logout(request)
    return redirect('homepage')


@login_required(login_url='login')
def my_bookings(request):
    """Show user's bookings."""
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    context = {'bookings': bookings}
    return render(request, 'autojobs/my_bookings.html', context)


def shop_detail(request, shop_id):
    """Show shop details and allow booking."""
    try:
        shop = Shop.objects.get(id=shop_id)
        context = {'shop': shop}
        return render(request, 'autojobs/shop_detail.html', context)
    except Shop.DoesNotExist:
        return render(request, 'autojobs/404.html', status=404)
