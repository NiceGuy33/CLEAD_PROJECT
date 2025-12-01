from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Avg, Q
from .models import Shop, Booking, Mechanic, UserProfile, Review, Notification, FavoriteShop, Payment
from math import radians, cos, sin, asin, sqrt
from django.http import HttpResponseForbidden, Http404


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two lat/lng points."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    return 6371 * c


@login_required(login_url='login')
def homepage(request):
    """Homepage with search and map."""
    from django.conf import settings
    # Get all shops for map display
    shops = Shop.objects.all()
    # Get user location from request if available
    user_lat = request.GET.get('lat')
    user_lng = request.GET.get('lng')
    
    # Calculate distances if location provided (for map markers)
    if user_lat and user_lng:
        try:
            user_lat = float(user_lat)
            user_lng = float(user_lng)
            for shop in shops:
                shop.distance_km = round(haversine_km(user_lat, user_lng, float(shop.latitude), float(shop.longitude)), 1)
        except (ValueError, TypeError):
            pass
    
    context = {
        'shops': shops, 
        'user': request.user
    }
    return render(request, 'autojobs/homepage.html', context)


@require_http_methods(['GET', 'POST'])
def login_view(request):
    """Handle user login."""
    # If user is already logged in, redirect to homepage
    if request.user.is_authenticated:
        return redirect('homepage')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Redirect to next page if specified, otherwise homepage
            next_url = request.GET.get('next', 'homepage')
            return redirect(next_url)
        else:
            return render(request, 'autojobs/login.html', {'error': 'Invalid credentials'})
    return render(request, 'autojobs/login.html')


@require_http_methods(['GET', 'POST'])
def signup_view(request):
    """Handle user registration."""
    # If user is already logged in, redirect to homepage
    if request.user.is_authenticated:
        return redirect('homepage')
    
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
    # Get all bookings with shop information preloaded
    bookings = Booking.objects.filter(
        user=request.user
    ).select_related('shop', 'mechanic').order_by('-created_at')
    context = {'bookings': bookings}
    return render(request, 'autojobs/my_bookings.html', context)


@login_required(login_url='login')
def cancel_booking(request, booking_id):
    """Cancel a booking (Feature 8)."""
    try:
        booking = Booking.objects.get(id=booking_id, user=request.user)
        
        if booking.status in ['completed', 'cancelled']:
            messages.error(request, 'This booking cannot be cancelled.')
            return redirect('my_bookings')
        
        booking.status = 'cancelled'
        booking.save()
        
        # Create notification
        Notification.objects.create(
            user=request.user,
            booking=booking,
            shop=booking.shop,
            notification_type='booking_cancelled',
            priority='high',
            title='Booking Cancelled',
            message=f'Your booking at {booking.shop.name if booking.shop else "the shop"} has been cancelled.'
        )
        
        messages.success(request, 'Booking cancelled successfully.')
        return redirect('my_bookings')
    except Booking.DoesNotExist:
        messages.error(request, 'Booking not found.')
        return redirect('my_bookings')


@login_required(login_url='login')
def reschedule_booking(request, booking_id):
    """Reschedule a booking (Feature 8)."""
    try:
        booking = Booking.objects.get(id=booking_id, user=request.user)
        
        if booking.status in ['completed', 'cancelled']:
            messages.error(request, 'This booking cannot be rescheduled.')
            return redirect('my_bookings')
        
        if request.method == 'POST':
            new_date = request.POST.get('date', '').strip()
            new_time = request.POST.get('time', '').strip()
            
            if not new_date or not new_time:
                messages.error(request, 'Please provide both date and time.')
                return redirect('my_bookings')
            
            try:
                from datetime import datetime
                datetime_str = f"{new_date} {new_time}"
                new_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
                
                booking.datetime = new_datetime
                booking.save()
                
                # Create notification
                Notification.objects.create(
                    user=request.user,
                    booking=booking,
                    shop=booking.shop,
                    notification_type='booking_rescheduled',
                    priority='normal',
                    title='Booking Rescheduled',
                    message=f'Your booking at {booking.shop.name if booking.shop else "the shop"} has been rescheduled to {new_datetime.strftime("%B %d, %Y at %I:%M %p")}.'
                )
                
                messages.success(request, f'Booking rescheduled to {new_datetime.strftime("%B %d, %Y at %I:%M %p")}.')
                return redirect('my_bookings')
            except ValueError as e:
                messages.error(request, f'Invalid date or time format: {str(e)}')
                return redirect('my_bookings')
        
        # GET request - show reschedule form
        context = {
            'booking': booking
        }
        return render(request, 'autojobs/reschedule_booking.html', context)
        
    except Booking.DoesNotExist:
        messages.error(request, 'Booking not found.')
        return redirect('my_bookings')


@login_required(login_url='login')
def find_mechanics(request):
    """Enhanced find mechanics with filtering, search, and sorting."""
    # Get user location from request if available
    user_lat = request.GET.get('lat')
    user_lng = request.GET.get('lng')
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    min_rating = request.GET.get('min_rating', '')
    max_distance = request.GET.get('max_distance', '')
    specialty_filter = request.GET.get('specialty', '')
    availability_filter = request.GET.get('availability', '')
    sort_by = request.GET.get('sort', 'distance')  # distance, rating, experience, reviews
    verified_only = request.GET.get('verified', '') == 'on'
    
    # Get all mechanics with their shops
    mechanics = Mechanic.objects.select_related('shop').all()
    
    # Apply availability filter
    if availability_filter == 'available':
        mechanics = mechanics.filter(is_available=True)
    elif availability_filter == 'unavailable':
        mechanics = mechanics.filter(is_available=False)
    
    # Apply verified filter
    if verified_only:
        mechanics = mechanics.filter(verified=True)
    
    # Apply search filter
    if search_query:
        mechanics = mechanics.filter(
            Q(name__icontains=search_query) |
            Q(certification__icontains=search_query) |
            Q(shop__name__icontains=search_query) |
            Q(bio__icontains=search_query)
        )
    
    # Apply rating filter
    if min_rating:
        try:
            min_rating = float(min_rating)
            mechanics = mechanics.filter(rating__gte=min_rating)
        except (ValueError, TypeError):
            pass
    
    # Apply specialty filter
    if specialty_filter:
        mechanics = mechanics.filter(specialties__contains=[specialty_filter])
    
    # Calculate distances if location provided
    mechanics_list = list(mechanics)
    if user_lat and user_lng:
        try:
            user_lat = float(user_lat)
            user_lng = float(user_lng)
            for mechanic in mechanics_list:
                if mechanic.shop:
                    mechanic.distance_km = round(
                        haversine_km(user_lat, user_lng, float(mechanic.shop.latitude), float(mechanic.shop.longitude)), 
                        1
                    )
                else:
                    mechanic.distance_km = None
            
            # Apply distance filter
            if max_distance:
                try:
                    max_distance = float(max_distance)
                    mechanics_list = [m for m in mechanics_list if getattr(m, 'distance_km', None) is not None and m.distance_km <= max_distance]
                except (ValueError, TypeError):
                    pass
            
            # Sort mechanics
            if sort_by == 'distance':
                mechanics_list = sorted(mechanics_list, key=lambda m: getattr(m, 'distance_km', 999) if getattr(m, 'distance_km', None) is not None else 999)
            elif sort_by == 'rating':
                mechanics_list = sorted(mechanics_list, key=lambda m: m.rating, reverse=True)
            elif sort_by == 'experience':
                mechanics_list = sorted(mechanics_list, key=lambda m: m.years_experience or 0, reverse=True)
            elif sort_by == 'reviews':
                mechanics_list = sorted(mechanics_list, key=lambda m: m.reviews_count, reverse=True)
        except (ValueError, TypeError):
            pass
    else:
        # Sort without distance
        if sort_by == 'rating':
            mechanics_list = sorted(mechanics_list, key=lambda m: m.rating, reverse=True)
        elif sort_by == 'experience':
            mechanics_list = sorted(mechanics_list, key=lambda m: m.years_experience or 0, reverse=True)
        elif sort_by == 'reviews':
            mechanics_list = sorted(mechanics_list, key=lambda m: m.reviews_count, reverse=True)
        elif sort_by == 'name':
            mechanics_list = sorted(mechanics_list, key=lambda m: m.name)
    
    # Get all unique specialties for filter dropdown
    all_specialties = set()
    for mechanic in Mechanic.objects.all():
        if mechanic.specialties:
            all_specialties.update(mechanic.specialties)
    all_specialties = sorted(list(all_specialties))
    
    context = {
        'mechanics': mechanics_list,
        'user_lat': user_lat,
        'user_lng': user_lng,
        'search_query': search_query,
        'min_rating': min_rating,
        'max_distance': max_distance,
        'specialty_filter': specialty_filter,
        'availability_filter': availability_filter,
        'sort_by': sort_by,
        'verified_only': verified_only,
        'all_specialties': all_specialties,
        'total_count': len(mechanics_list)
    }
    return render(request, 'autojobs/find_mechanics.html', context)


@login_required(login_url='login')
def all_shops(request):
    """Show all shops for booking with advanced filters (Feature 7)."""
    # Get user location from request if available
    user_lat = request.GET.get('lat')
    user_lng = request.GET.get('lng')
    
    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    service_filter = request.GET.get('service', '')
    min_rating = request.GET.get('min_rating', '')
    max_distance = request.GET.get('max_distance', '')
    is_24_7_filter = request.GET.get('is_24_7', '')
    sort_by = request.GET.get('sort', 'distance')  # distance, rating, name
    
    shops = Shop.objects.all()
    
    # Apply search filter
    if search_query:
        shops = shops.filter(name__icontains=search_query)
    
    # Apply service filter
    if service_filter:
        shops = shops.filter(services__icontains=service_filter)
    
    # Apply rating filter
    if min_rating:
        try:
            min_rating = float(min_rating)
            shops = shops.filter(rating__gte=min_rating)
        except (ValueError, TypeError):
            pass
    
    # Apply 24/7 filter
    if is_24_7_filter == 'true':
        shops = shops.filter(is_24_7=True)
    
    # Calculate distances if location provided
    shops_list = list(shops)
    if user_lat and user_lng:
        try:
            user_lat = float(user_lat)
            user_lng = float(user_lng)
            for shop in shops_list:
                shop.distance_km = round(haversine_km(user_lat, user_lng, float(shop.latitude), float(shop.longitude)), 1)
            
            # Apply distance filter
            if max_distance:
                try:
                    max_distance = float(max_distance)
                    shops_list = [s for s in shops_list if getattr(s, 'distance_km', 999) <= max_distance]
                except (ValueError, TypeError):
                    pass
            
            # Sort shops
            if sort_by == 'distance':
                shops_list = sorted(shops_list, key=lambda s: getattr(s, 'distance_km', 999))
            elif sort_by == 'rating':
                shops_list = sorted(shops_list, key=lambda s: s.rating, reverse=True)
            elif sort_by == 'name':
                shops_list = sorted(shops_list, key=lambda s: s.name)
        except (ValueError, TypeError):
            pass
    else:
        # Sort without distance
        if sort_by == 'rating':
            shops_list = sorted(shops_list, key=lambda s: s.rating, reverse=True)
        elif sort_by == 'name':
            shops_list = sorted(shops_list, key=lambda s: s.name)
    
    context = {
        'shops': shops_list,
        'user_lat': user_lat,
        'user_lng': user_lng,
        'search_query': search_query,
        'service_filter': service_filter,
        'min_rating': min_rating,
        'max_distance': max_distance,
        'is_24_7_filter': is_24_7_filter,
        'sort_by': sort_by,
        'service_choices': Booking.SERVICE_CHOICES
    }
    return render(request, 'autojobs/all_shops.html', context)


@login_required(login_url='login')
def help_support(request):
    """Help and support page."""
    return render(request, 'autojobs/help_support.html')


#


@login_required(login_url='login')
def emergency_services(request):
    """Show 24/7 emergency service shops (Feature 10)."""
    # Get user location from request if available
    user_lat = request.GET.get('lat')
    user_lng = request.GET.get('lng')
    
    # Get only 24/7 shops
    shops = Shop.objects.filter(is_24_7=True)
    
    # Calculate distances if location provided
    shops_list = list(shops)
    if user_lat and user_lng:
        try:
            user_lat = float(user_lat)
            user_lng = float(user_lng)
            for shop in shops_list:
                shop.distance_km = round(haversine_km(user_lat, user_lng, float(shop.latitude), float(shop.longitude)), 1)
            # Sort by distance
            shops_list = sorted(shops_list, key=lambda s: getattr(s, 'distance_km', 999))
        except (ValueError, TypeError):
            pass
    
    context = {
        'shops': shops_list,
        'user_lat': user_lat,
        'user_lng': user_lng
    }
    return render(request, 'autojobs/emergency_services.html', context)


@login_required(login_url='login')
def user_profile(request):
    """Enhanced user profile page with statistics and achievements."""
    from django.db.models import Sum, Count, Q
    from django.utils import timezone
    
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Update statistics
    bookings = Booking.objects.filter(user=request.user)
    bookings_count = bookings.count()
    completed_bookings = bookings.filter(status='completed')
    completed_count = completed_bookings.count()
    
    # Calculate total spent
    total_spent = completed_bookings.aggregate(
        total=Sum('total_cost')
    )['total'] or 0
    
    # Update profile statistics
    profile.total_bookings = bookings_count
    profile.total_spent = total_spent
    profile.last_active = timezone.now()
    profile.update_membership_tier()
    profile.save()
    
    # Get favorite shop (most booked)
    favorite_shop = None
    favorite_shop_data = completed_bookings.exclude(shop__isnull=True).values('shop__name', 'shop__id').annotate(
        count=Count('id')
    ).order_by('-count').first()
    
    if favorite_shop_data and favorite_shop_data.get('shop__id'):
        try:
            favorite_shop = Shop.objects.get(id=favorite_shop_data['shop__id'])
            profile.favorite_shop_id = favorite_shop.id
            profile.save()
        except Shop.DoesNotExist:
            profile.favorite_shop_id = None
            profile.save()
    
    # Get recent activity
    recent_bookings = bookings.order_by('-created_at')[:5]
    recent_reviews = Review.objects.filter(user=request.user).order_by('-created_at')[:5]
    
    # Calculate profile completion
    completion_percentage = profile.get_profile_completion_percentage()
    
    # Get membership benefits
    membership_benefits = {
        'bronze': {'discount': '0%', 'points_multiplier': 1, 'priority_support': False},
        'silver': {'discount': '5%', 'points_multiplier': 1.2, 'priority_support': False},
        'gold': {'discount': '10%', 'points_multiplier': 1.5, 'priority_support': True},
        'platinum': {'discount': '15%', 'points_multiplier': 2, 'priority_support': True},
    }
    
    if request.method == 'POST':
        # Update user basic info
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        # Handle avatar upload
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        
        # Update profile info
        profile.phone = request.POST.get('phone', '')
        profile.address = request.POST.get('address', '')
        profile.city = request.POST.get('city', '')
        profile.state = request.POST.get('state', '')
        profile.zip_code = request.POST.get('zip_code', '')
        profile.country = request.POST.get('country', 'Philippines')
        profile.bio = request.POST.get('bio', '')
        profile.vehicle_make = request.POST.get('vehicle_make', '')
        profile.vehicle_model = request.POST.get('vehicle_model', '')
        profile.vehicle_color = request.POST.get('vehicle_color', '')
        profile.vehicle_vin = request.POST.get('vehicle_vin', '')
        profile.preferred_contact_method = request.POST.get('preferred_contact_method', 'email')
        
        vehicle_year = request.POST.get('vehicle_year')
        if vehicle_year:
            try:
                profile.vehicle_year = int(vehicle_year)
            except ValueError:
                profile.vehicle_year = None
        else:
            profile.vehicle_year = None
        
        profile.vehicle_plate_number = request.POST.get('vehicle_plate_number', '')
        
        # Handle date of birth
        dob = request.POST.get('date_of_birth')
        if dob:
            try:
                from datetime import datetime
                profile.date_of_birth = datetime.strptime(dob, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        profile.gender = request.POST.get('gender', '')
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('user_profile')
    
    context = {
        'profile': profile,
        'user': request.user,
        'bookings_count': bookings_count,
        'completed_count': completed_count,
        'total_spent': total_spent,
        'favorite_shop': favorite_shop,
        'recent_bookings': recent_bookings,
        'recent_reviews': recent_reviews,
        'completion_percentage': completion_percentage,
        'membership_benefits': membership_benefits.get(profile.membership_tier, {}),
    }
    return render(request, 'autojobs/user_profile.html', context)


@login_required(login_url='login')
def change_password(request):
    """Change user password."""
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if not request.user.check_password(old_password):
            messages.error(request, 'Current password is incorrect.')
            return redirect('user_profile')
        
        if new_password != confirm_password:
            messages.error(request, 'New passwords do not match.')
            return redirect('user_profile')
        
        if len(new_password) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return redirect('user_profile')
        
        request.user.set_password(new_password)
        request.user.save()
        update_session_auth_hash(request, request.user)
        messages.success(request, 'Password changed successfully!')
        return redirect('user_profile')
    
    return redirect('user_profile')


@login_required(login_url='login')
def submit_review(request, booking_id):
    """Submit a review for a completed booking (Feature 2)."""
    try:
        booking = Booking.objects.get(id=booking_id, user=request.user, status='completed')
        
        if request.method == 'POST':
            rating = request.POST.get('rating')
            comment = request.POST.get('comment', '').strip()
            
            if rating:
                try:
                    rating = int(rating)
                    if rating < 1 or rating > 5:
                        messages.error(request, 'Rating must be between 1 and 5.')
                        return redirect('my_bookings')
                    
                    review, created = Review.objects.get_or_create(
                        user=request.user,
                        shop=booking.shop,
                        booking=booking,
                        defaults={
                            'rating': rating,
                            'comment': comment,
                            'is_verified': True
                        }
                    )
                    
                    if not created:
                        review.rating = rating
                        review.comment = comment
                        review.save()
                    
                    # Update shop rating
                    all_reviews = Review.objects.filter(shop=booking.shop)
                    if all_reviews.exists():
                        booking.shop.rating = round(all_reviews.aggregate(Avg('rating'))['rating__avg'] or 0, 1)
                        booking.shop.reviews_count = all_reviews.count()
                        booking.shop.save()
                    
                    messages.success(request, 'Thank you for your review!')
                    return redirect('my_bookings')
                except (ValueError, TypeError):
                    messages.error(request, 'Invalid rating value.')
        
        return redirect('my_bookings')
    except Booking.DoesNotExist:
        messages.error(request, 'Booking not found.')
        return redirect('my_bookings')


@login_required(login_url='login')
def notifications(request):
    """Enhanced notifications view with filtering and grouping."""
    notifications_list = Notification.objects.filter(user=request.user)
    
    # Filter by type if provided
    notification_type = request.GET.get('type', '')
    if notification_type:
        notifications_list = notifications_list.filter(notification_type=notification_type)
    
    # Filter by read status
    read_filter = request.GET.get('read', '')
    if read_filter == 'unread':
        notifications_list = notifications_list.filter(is_read=False)
    elif read_filter == 'read':
        notifications_list = notifications_list.filter(is_read=True)
    
    # Filter by priority
    priority_filter = request.GET.get('priority', '')
    if priority_filter:
        notifications_list = notifications_list.filter(priority=priority_filter)
    
    notifications_list = notifications_list[:100]  # Limit to 100 most recent
    
    # Group notifications by date
    from collections import defaultdict
    from django.utils import timezone
    from datetime import timedelta
    
    grouped_notifications = defaultdict(list)
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)
    
    for notification in notifications_list:
        notif_date = notification.created_at.date()
        if notif_date == today:
            group = 'Today'
        elif notif_date == yesterday:
            group = 'Yesterday'
        elif notif_date >= today - timedelta(days=7):
            group = 'This Week'
        elif notif_date >= today - timedelta(days=30):
            group = 'This Month'
        else:
            group = notification.created_at.strftime('%B %Y')
        grouped_notifications[group].append(notification)
    
    # Get counts
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    total_count = Notification.objects.filter(user=request.user).count()
    
    # Get notification type counts
    type_counts = {}
    for notif_type, _ in Notification.NOTIFICATION_TYPES:
        count = Notification.objects.filter(
            user=request.user,
            notification_type=notif_type
        ).count()
        if count > 0:
            type_counts[notif_type] = count
    
    context = {
        'notifications': notifications_list,
        'grouped_notifications': dict(grouped_notifications),
        'unread_count': unread_count,
        'total_count': total_count,
        'type_counts': type_counts,
        'notification_types': Notification.NOTIFICATION_TYPES,
        'current_filter': {
            'type': notification_type,
            'read': read_filter,
            'priority': priority_filter,
        }
    }
    return render(request, 'autojobs/notifications.html', context)


@login_required(login_url='login')
def mark_notification_read(request, notification_id):
    """Mark a notification as read or delete it when requested."""
    try:
        notification = Notification.objects.get(id=notification_id, user=request.user)
        # Handle delete action via POST flag to avoid needing a separate route
        if request.method == 'POST' and request.POST.get('delete'):
            notification.delete()
            messages.success(request, 'Notification deleted.')
            return redirect('notifications')

        # Default: mark as read
        notification.mark_as_read()
        # If there's an action URL, redirect there
        if notification.action_url and request.GET.get('redirect') == 'true':
            return redirect(notification.action_url)
        messages.success(request, 'Notification marked as read.')
        return redirect('notifications')
    except Notification.DoesNotExist:
        messages.error(request, 'Notification not found.')
        return redirect('notifications')


@login_required(login_url='login')
def mark_all_notifications_read(request):
    """Mark all notifications as read."""
    from django.utils import timezone
    Notification.objects.filter(user=request.user, is_read=False).update(
        is_read=True,
        read_at=timezone.now()
    )
    messages.success(request, 'All notifications marked as read.')
    return redirect('notifications')


@login_required(login_url='login')
@require_http_methods(['POST'])
def delete_notification(request, notification_id):
    """Permanently delete a notification owned by the current user."""
    try:
        notification = Notification.objects.get(id=notification_id)
        if notification.user_id != request.user.id:
            return HttpResponseForbidden('Not allowed')
        notification.delete()
        messages.success(request, 'Notification deleted.')
    except Notification.DoesNotExist:
        messages.error(request, 'Notification not found.')
    return redirect('notifications')


@login_required(login_url='login')
def toggle_favorite(request, shop_id):
    """Add or remove shop from favorites (Feature 6)."""
    try:
        shop = Shop.objects.get(id=shop_id)
        favorite, created = FavoriteShop.objects.get_or_create(
            user=request.user,
            shop=shop
        )
        
        if not created:
            # Already favorited, remove it
            favorite.delete()
            messages.success(request, f'{shop.name} removed from favorites.')
            is_favorite = False
        else:
            messages.success(request, f'{shop.name} added to favorites!')
            is_favorite = True
        
        return redirect('shop_detail', shop_id=shop_id)
    except Shop.DoesNotExist:
        messages.error(request, 'Shop not found.')
        return redirect('homepage')


@login_required(login_url='login')
def favorite_shops(request):
    """View user's favorite shops (Feature 6)."""
    favorites = FavoriteShop.objects.filter(user=request.user).select_related('shop')
    shops = [fav.shop for fav in favorites]
    
    # Get user location if available
    user_lat = request.GET.get('lat')
    user_lng = request.GET.get('lng')
    
    shops_with_distance = []
    for shop in shops:
        distance_km = None
        if user_lat and user_lng:
            try:
                user_lat = float(user_lat)
                user_lng = float(user_lng)
                distance_km = round(haversine_km(user_lat, user_lng, float(shop.latitude), float(shop.longitude)), 1)
            except (ValueError, TypeError):
                pass
        shops_with_distance.append({
            'shop': shop,
            'distance_km': distance_km
        })
    
    context = {
        'shops': shops_with_distance,
        'user_lat': user_lat,
        'user_lng': user_lng
    }
    return render(request, 'autojobs/favorite_shops.html', context)


@login_required(login_url='login')
def payment_history(request):
    """View user's payment history (Feature 9)."""
    payments = Payment.objects.filter(booking__user=request.user).select_related('booking', 'booking__shop').order_by('-created_at')
    
    context = {
        'payments': payments
    }
    return render(request, 'autojobs/payment_history.html', context)


@login_required(login_url='login')
def service_history(request, booking_id):
    """View detailed service history and receipt for a booking (Feature 4)."""
    try:
        booking = Booking.objects.get(id=booking_id, user=request.user)
        
        # Generate receipt number if not exists
        if not booking.receipt_number:
            booking.generate_receipt_number()
        
        context = {
            'booking': booking
        }
        return render(request, 'autojobs/service_history.html', context)
    except Booking.DoesNotExist:
        messages.error(request, 'Booking not found.')
        return redirect('my_bookings')


@login_required(login_url='login')
@require_http_methods(['GET', 'POST'])
def shop_detail(request, shop_id):
    """Show shop details and allow booking."""
    try:
        shop = Shop.objects.get(id=shop_id)
        # Get mechanics for this shop
        mechanics = Mechanic.objects.filter(shop=shop, is_available=True)
        
        # Get user location from request if available
        user_lat = request.GET.get('lat')
        user_lng = request.GET.get('lng')
        distance_km = None
        
        if user_lat and user_lng:
            try:
                user_lat = float(user_lat)
                user_lng = float(user_lng)
                distance_km = round(haversine_km(user_lat, user_lng, float(shop.latitude), float(shop.longitude)), 1)
            except (ValueError, TypeError):
                pass
        
        # Get first available mechanic or create a default one for display
        mechanic = mechanics.first()
        if not mechanic:
            # Create a default mechanic display if none exists
            mechanic = {
                'name': 'Available Technician',
                'certification': 'Certified Auto Technician',
                'rating': shop.rating,
                'reviews_count': shop.reviews_count
            }
        
        # Get reviews for this shop (Feature 2)
        reviews = Review.objects.filter(shop=shop).select_related('user').order_by('-created_at')[:10]
        
        # Get user's completed bookings for this shop (to show review option)
        user_can_review = False
        user_booking = None
        is_favorite = False
        if request.user.is_authenticated:
            user_booking = Booking.objects.filter(
                user=request.user,
                shop=shop,
                status='completed'
            ).exclude(review__isnull=False).first()
            user_can_review = user_booking is not None
            # Check if shop is in favorites (Feature 6)
            is_favorite = FavoriteShop.objects.filter(user=request.user, shop=shop).exists()
        
        # Handle review submission (Feature 2)
        if request.method == 'POST' and 'submit_review' in request.POST and request.user.is_authenticated:
            rating = request.POST.get('rating')
            comment = request.POST.get('comment', '').strip()
            booking_id = request.POST.get('booking_id')
            
            if rating:
                try:
                    rating = int(rating)
                    booking_obj = None
                    if booking_id:
                        try:
                            booking_obj = Booking.objects.get(id=booking_id, user=request.user, shop=shop)
                        except Booking.DoesNotExist:
                            pass
                    
                    review, created = Review.objects.get_or_create(
                        user=request.user,
                        shop=shop,
                        booking=booking_obj,
                        defaults={
                            'rating': rating,
                            'comment': comment,
                            'is_verified': booking_obj is not None
                        }
                    )
                    
                    if not created:
                        review.rating = rating
                        review.comment = comment
                        review.save()
                    
                    # Update shop rating
                    all_reviews = Review.objects.filter(shop=shop)
                    if all_reviews.exists():
                        shop.rating = round(all_reviews.aggregate(Avg('rating'))['rating__avg'] or 0, 1)
                        shop.reviews_count = all_reviews.count()
                        shop.save()
                    
                    messages.success(request, 'Thank you for your review!')
                    return redirect('shop_detail', shop_id=shop_id)
                except (ValueError, TypeError):
                    messages.error(request, 'Invalid rating value.')
        
        # Handle booking submission
        if request.method == 'POST' and 'submit_booking' in request.POST:
            from datetime import datetime
            import traceback
            
            service_type = request.POST.get('service_type', '').strip()
            date = request.POST.get('date', '').strip()
            time = request.POST.get('time', '').strip()
            notes = request.POST.get('notes', '').strip()
            
            # Validate service type
            valid_service_types = [choice[0] for choice in Booking.SERVICE_CHOICES]
            if not service_type:
                messages.error(request, 'Please select a service type by clicking on one of the service options.')
            elif service_type not in valid_service_types:
                messages.error(request, f'Invalid service type selected. Please try again.')
            elif not date:
                messages.error(request, 'Please select a date.')
            elif not time:
                messages.error(request, 'Please select a time.')
            else:
                try:
                    # Combine date and time
                    if ':' in time and len(time) == 5:  # HH:MM format
                        datetime_str = f"{date} {time}"
                        booking_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M")
                    else:
                        datetime_str = f"{date} {time}"
                        booking_datetime = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
                    
                    # Calculate duration and price based on service type if not provided
                    defaults = Booking.SERVICE_DEFAULTS.get(service_type, {})
                    duration = defaults.get('duration')
                    price = defaults.get('price')

                    # Get mechanic (only if it's a Mechanic object, not a dict)
                    mechanic_obj = None
                    if isinstance(mechanic, Mechanic):
                        mechanic_obj = mechanic
                    elif mechanics.exists():
                        mechanic_obj = mechanics.first()
                    
                    # Create booking and validate for conflicts
                    booking = Booking(
                        user=request.user,
                        shop=shop,
                        mechanic=mechanic_obj,
                        service_type=service_type,
                        datetime=booking_datetime,
                        notes=notes,
                        status='requested',
                        duration_minutes=duration or 60,
                        total_cost=price or None,
                    )

                    conflict, reason = booking.conflicts_with_existing()
                    if conflict:
                        messages.error(request, f'Cannot create booking: {reason}')
                        return redirect('shop_detail', shop_id=shop_id)

                    # If shop is not 24/7, ensure booking time is within operating hours
                    if not shop.is_24_7:
                        day_name = booking_datetime.strftime('%A').lower()
                        open_field = getattr(shop, f"{day_name}_open", None)
                        close_field = getattr(shop, f"{day_name}_close", None)
                        if open_field and close_field:
                            if not (open_field <= booking_datetime.time() <= close_field):
                                messages.error(request, 'Selected time is outside shop operating hours.')
                                return redirect('shop_detail', shop_id=shop_id)
                        else:
                            messages.error(request, 'This shop does not have operating hours set for the selected day.')
                            return redirect('shop_detail', shop_id=shop_id)

                    # Persist booking to DB (calls save, which performs additional validation)
                    booking.save()
                    
                    # Create notification for booking confirmation (Feature 5)
                    Notification.objects.create(
                        user=request.user,
                        booking=booking,
                        shop=shop,
                        notification_type='booking_confirmed',
                        priority='normal',
                        title='Booking Confirmed',
                        message=f'Your booking at {shop.name} is confirmed for {booking_datetime.strftime("%B %d, %Y at %I:%M %p")}.',
                        action_url=f'/shop/{shop.id}/',
                        action_text='View Booking'
                    )
                    
                    messages.success(request, 'Booking confirmed! The shop will contact you soon.')
                    return redirect('my_bookings')
                except ValueError as e:
                    messages.error(request, f'Invalid date or time format. Error: {str(e)}')
                except Exception as e:
                    error_msg = str(e)
                    messages.error(request, f'Error creating booking: {error_msg}')
                    print(f"Booking error: {error_msg}")
                    traceback.print_exc()
        
        # Check if shop is open now (Feature 3)
        is_open_now = shop.is_open_now()
        
        context = {
            'shop': shop,
            'mechanic': mechanic,
            'mechanics': mechanics,
            'distance_km': distance_km,
            'reviews': reviews,
            'user_can_review': user_can_review,
            'user_booking': user_booking,
            'is_open_now': is_open_now,
            'is_favorite': is_favorite
        }
        return render(request, 'autojobs/shop_detail.html', context)
    except Shop.DoesNotExist:
        return render(request, 'autojobs/404.html', status=404)
