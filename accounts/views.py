from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib import messages
from .models import Profile
from datetime import datetime, date
import re
from django.conf import settings
from django.core.mail import send_mail, EmailMessage
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.template.loader import render_to_string
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from django.contrib.auth.tokens import default_token_generator
from django.utils import timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm
from django.contrib.auth import update_session_auth_hash
from django.utils import timezone
from datetime import timedelta
from django.core.paginator import Paginator
from django.db.models import Q

# Registration view

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone_number = request.POST.get('phone_number')
        sex = request.POST.get('sex')
        birthdate = request.POST.get('birthdate')
        country = request.POST.get('country')
        region = request.POST.get('region')
        current_address = request.POST.get('current_address')
        if password != password2:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'register.html')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return render(request, 'register.html')
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists!')
            return render(request, 'register.html')
        # Phone validation patterns for different countries
        phone_patterns = {
            'Ethiopia': r'^((\+2519\d{8})|(09\d{8}))$',
            'Kenya': r'^((\+2547\d{8})|(07\d{8}))$',
            'Uganda': r'^((\+2567\d{8})|(07\d{8}))$',
            'Tanzania': r'^((\+2557\d{8})|(07\d{8}))$',
            'South Africa': r'^((\+27[6-8]\d{8})|(0[6-8]\d{8}))$',
            'Nigeria': r'^((\+234[7-9]\d{8})|(0[7-9]\d{8}))$',
            'Ghana': r'^((\+233[2-9]\d{8})|(0[2-9]\d{8}))$',
            'Egypt': r'^((\+20[1-2]\d{8})|(01[1-2]\d{8}))$',
            'United States': r'^\+1\d{10}$',
            'United Kingdom': r'^\+44\d{10}$',
            'Canada': r'^\+1\d{10}$',
            'Australia': r'^\+61\d{9}$',
            'Germany': r'^\+49\d{10,11}$',
            'France': r'^\+33\d{9}$',
            'Italy': r'^\+39\d{10}$',
            'Spain': r'^\+34\d{9}$',
            'India': r'^\+91\d{10}$',
            'China': r'^\+86\d{11}$',
            'Japan': r'^\+81\d{10}$',
            'Brazil': r'^\+55\d{10,11}$',
            'Mexico': r'^\+52\d{10}$',
        }
        
        # Validate phone number based on selected country
        if country in phone_patterns:
            if not re.match(phone_patterns[country], phone_number):
                messages.error(request, f'Please enter a valid {country} phone number.')
                return render(request, 'register.html')
        else:
            # Generic validation for other countries
            if not re.match(r'^\+?\d{7,15}$', phone_number):
                messages.error(request, f'Please enter a valid {country} phone number.')
                return render(request, 'register.html')
        # Validate birthdate (at least 18 years old)
        try:
            birthdate_obj = datetime.strptime(birthdate, '%Y-%m-%d').date()
            today = date.today()
            age = today.year - birthdate_obj.year - ((today.month, today.day) < (birthdate_obj.month, birthdate_obj.day))
            if age < 18:
                messages.error(request, 'You must be at least 18 years old to register.')
                return render(request, 'register.html')
        except Exception:
            messages.error(request, 'Invalid birthdate format.')
            return render(request, 'register.html')
        # Password validation: min 8 chars, 1 uppercase, 1 lowercase, 1 digit, 1 special char
        if not re.match(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+\-=[\]{};':\"\\|,.<>/?]).{8,}$", password):
            messages.error(request, 'Password must be at least 8 characters long and include uppercase, lowercase, digit, and special character.')
            return render(request, 'register.html')
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.is_active = False
        user.save()
        profile = Profile.objects.create(
            user=user,
            phone_number=phone_number,
            sex=sex,
            birthdate=birthdate,
            country=country,
            region=region,
            current_address=current_address,
            activation_sent_at=timezone.now()
        )
        # Send verification email
        current_site = get_current_site(request)
        subject = 'Activate Your Account'
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_link = request.build_absolute_uri(
            reverse('activate', kwargs={'uidb64': uid, 'token': token})
        )
        message = render_to_string('activation_email.html', {
            'user': user,
            'activation_link': activation_link,
            'domain': current_site.domain,
        })
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)
        messages.success(request, 'Please check your email to activate your account.')
        return redirect('login')
    return render(request, 'register.html')

# Login view

def login(request):
    if request.method == 'POST':
        username_or_email = request.POST.get('username')
        password = request.POST.get('password')
        
        # Check if input is email or username
        if '@' in username_or_email:
            # Input is an email
            try:
                user_obj = User.objects.get(email=username_or_email)
                username = user_obj.username
            except User.DoesNotExist:
                user_obj = None
                username = username_or_email
        else:
            # Input is a username
            try:
                user_obj = User.objects.get(username=username_or_email)
                username = username_or_email
            except User.DoesNotExist:
                user_obj = None
                username = username_or_email
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            profile = Profile.objects.get(user=user)
            if not profile.email_verified:
                messages.error(request, 'Please verify your email before logging in.')
                return render(request, 'login.html')
            auth_login(request, user)
            return redirect('home')
        else:
            if user_obj and not user_obj.is_active:
                messages.error(request, 'Please verify your email before logging in.')
                return render(request, 'login.html')
            messages.error(request, 'Invalid username/email or password!')
            return render(request, 'login.html')
    return render(request, 'login.html')

# Logout view
def logout(request):
    auth_logout(request)
    return redirect('login')

def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user is not None:
        profile = Profile.objects.get(user=user)
        if profile.activation_sent_at and (timezone.now() - profile.activation_sent_at).days > 3:
            messages.error(request, 'Activation link has expired! Please register again or request a new activation email.')
            return redirect('login')
        if default_token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            profile.email_verified = True
            profile.save()
            messages.success(request, 'You are activated! Please log in to continue.')
            return redirect('login')
        else:
            messages.error(request, 'Activation link is invalid!')
            return redirect('login')

@login_required
def profile(request):
    user = request.user
    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        profile = None
    return render(request, 'profile.html', {'user': user, 'profile': profile})

@csrf_protect
@login_required
def edit_profile(request):
    user = request.user
    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        profile = None
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        if profile:
            profile.phone_number = request.POST.get('phone_number', profile.phone_number)
            profile.sex = request.POST.get('sex', profile.sex)
            profile.birthdate = request.POST.get('birthdate', profile.birthdate)
            profile.country = request.POST.get('country', profile.country)
            profile.region = request.POST.get('region', profile.region)
            profile.current_address = request.POST.get('current_address', profile.current_address)
            if 'profile_pic' in request.FILES:
                profile.profile_pic = request.FILES['profile_pic']
            profile.save()
        return redirect('profile')
    return render(request, 'edit_profile.html', {'user': user, 'profile': profile})

@csrf_protect
@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important!
            messages.success(request, 'Your password was successfully updated!')
            return redirect('change_password')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'change_password.html', {'form': form})

def about(request):
    """About page view with interactive features"""
    context = {
        'stats': {
            'customers': 15000,
            'products': 5000,
            'countries': 25,
            'years': 5
        },
        'team_members': [
            {
                'name': 'Sarah Johnson',
                'position': 'CEO & Founder',
                'bio': 'Passionate about creating seamless shopping experiences',
                'image': 'https://images.unsplash.com/photo-1494790108755-2616b612b786?w=150&h=150&fit=crop&crop=face',
                'social': {'linkedin': '#', 'twitter': '#', 'email': 'sarah@ecommerce.com'}
            },
            {
                'name': 'Michael Chen',
                'position': 'CTO',
                'bio': 'Technology enthusiast with 10+ years in e-commerce',
                'image': 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face',
                'social': {'linkedin': '#', 'twitter': '#', 'email': 'michael@ecommerce.com'}
            },
            {
                'name': 'Emily Rodriguez',
                'position': 'Head of Design',
                'bio': 'Creating beautiful and intuitive user experiences',
                'image': 'https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&h=150&fit=crop&crop=face',
                'social': {'linkedin': '#', 'twitter': '#', 'email': 'emily@ecommerce.com'}
            },
            {
                'name': 'David Kim',
                'position': 'Marketing Director',
                'bio': 'Driving growth through innovative marketing strategies',
                'image': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face',
                'social': {'linkedin': '#', 'twitter': '#', 'email': 'david@ecommerce.com'}
            }
        ],
        'timeline': [
            {'year': '2019', 'title': 'Founded', 'description': 'Started with a vision to revolutionize online shopping'},
            {'year': '2020', 'title': 'First 1000 Customers', 'description': 'Reached our first major milestone'},
            {'year': '2021', 'title': 'International Expansion', 'description': 'Launched in 10 new countries'},
            {'year': '2022', 'title': 'Mobile App Launch', 'description': 'Released our award-winning mobile application'},
            {'year': '2023', 'title': 'AI Integration', 'description': 'Implemented AI-powered recommendations'},
            {'year': '2024', 'title': 'Future Ready', 'description': 'Continuing to innovate and grow'}
        ]
    }
    return render(request, 'about.html', context)

def service(request):
    """Service page view with interactive features"""
    context = {
        'services': [
            {
                'title': 'E-commerce Solutions',
                'icon': 'fas fa-shopping-cart',
                'description': 'Complete online store setup with payment processing, inventory management, and order tracking.',
                'features': ['Secure Payment Gateway', 'Inventory Management', 'Order Tracking', 'Multi-language Support'],
                'color': '#667eea',
                'price': 'Starting from $99/month'
            },
            {
                'title': 'Mobile App Development',
                'icon': 'fas fa-mobile-alt',
                'description': 'Native and cross-platform mobile applications for iOS and Android with seamless integration.',
                'features': ['iOS & Android Apps', 'Push Notifications', 'Offline Mode', 'App Store Publishing'],
                'color': '#f093fb',
                'price': 'Starting from $299/month'
            },
            {
                'title': 'Digital Marketing',
                'icon': 'fas fa-chart-line',
                'description': 'Comprehensive digital marketing strategies to boost your online presence and drive sales.',
                'features': ['SEO Optimization', 'Social Media Marketing', 'Email Campaigns', 'Analytics & Reporting'],
                'color': '#4facfe',
                'price': 'Starting from $199/month'
            },
            {
                'title': 'Customer Support',
                'icon': 'fas fa-headset',
                'description': '24/7 customer support with multiple channels including chat, email, and phone support.',
                'features': ['Live Chat Support', 'Email Support', 'Phone Support', 'Knowledge Base'],
                'color': '#43e97b',
                'price': 'Starting from $149/month'
            },
            {
                'title': 'Analytics & Insights',
                'icon': 'fas fa-chart-bar',
                'description': 'Advanced analytics and reporting to understand customer behavior and optimize performance.',
                'features': ['Real-time Analytics', 'Customer Insights', 'Performance Reports', 'Custom Dashboards'],
                'color': '#fa709a',
                'price': 'Starting from $79/month'
            },
            {
                'title': 'Security & Compliance',
                'icon': 'fas fa-shield-alt',
                'description': 'Enterprise-grade security solutions to protect your business and customer data.',
                'features': ['SSL Certificates', 'PCI Compliance', 'Data Encryption', 'Regular Security Audits'],
                'color': '#ffecd2',
                'price': 'Starting from $129/month'
            }
        ],
        'testimonials': [
            {
                'name': 'John Smith',
                'position': 'CEO, TechStart Inc.',
                'content': 'The e-commerce solution transformed our business. Sales increased by 300% in the first quarter!',
                'rating': 5,
                'image': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=80&h=80&fit=crop&crop=face'
            },
            {
                'name': 'Sarah Johnson',
                'position': 'Founder, Fashion Boutique',
                'content': 'Outstanding customer support and the mobile app has made shopping so much easier for our customers.',
                'rating': 5,
                'image': 'https://images.unsplash.com/photo-1494790108755-2616b612b786?w=80&h=80&fit=crop&crop=face'
            },
            {
                'name': 'Mike Chen',
                'position': 'Marketing Director, Global Retail',
                'content': 'The analytics insights helped us understand our customers better and optimize our marketing campaigns.',
                'rating': 5,
                'image': 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=80&h=80&fit=crop&crop=face'
            }
        ],
        'faqs': [
            {
                'question': 'How long does it take to set up an e-commerce store?',
                'answer': 'Our standard e-commerce setup takes 2-3 weeks, including design, development, and testing phases.'
            },
            {
                'question': 'Do you provide ongoing support and maintenance?',
                'answer': 'Yes, we offer 24/7 support and regular maintenance updates to ensure your platform runs smoothly.'
            },
            {
                'question': 'Can I integrate with existing payment gateways?',
                'answer': 'Absolutely! We support all major payment gateways including Stripe, PayPal, and Square.'
            },
            {
                'question': 'Is the platform mobile-responsive?',
                'answer': 'Yes, all our solutions are fully responsive and optimized for mobile devices.'
            },
            {
                'question': 'Do you offer custom development services?',
                'answer': 'Yes, we provide custom development services tailored to your specific business requirements.'
            },
            {
                'question': 'What security measures do you implement?',
                'answer': 'We implement enterprise-grade security including SSL certificates, data encryption, and regular security audits.'
            }
        ]
    }
    return render(request, 'service.html', context)

def contact(request):
    """Contact Us page view with email sending"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        full_message = f"From: {name} <{email}>\n\n{message}"
        mail = EmailMessage(
            subject=f"Contact Form Submission from {name}",
            body=full_message,
            from_email=settings.EMAIL_HOST_USER,
            to=["wcom06@gmail.com"],
            reply_to=[email],
        )
        mail.send(fail_silently=False)
        messages.success(request, 'Your message has been sent! Thank you for contacting us.')
        return redirect('contact')
    return render(request, 'contact.html')

def custom_password_reset_confirm(request, uidb64, token):
    """Custom password reset confirm view with expiration handling"""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    if user is not None:
        # Check if the token is valid
        if default_token_generator.check_token(user, token):
            if request.method == 'POST':
                form = SetPasswordForm(user, request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Your password has been successfully reset!')
                    return redirect('password_reset_complete')
            else:
                form = SetPasswordForm(user)
            return render(request, 'password_reset_confirm.html', {'form': form})
        else:
            # Token is invalid or expired
            messages.error(request, 'The password reset link is invalid or has expired. Please request a new password reset.')
            return redirect('password_reset')
    else:
        # User doesn't exist
        messages.error(request, 'The password reset link is invalid. Please request a new password reset.')
        return redirect('password_reset')

# Admin User Management Views

def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.is_staff

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard view"""
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()
    verified_users = Profile.objects.filter(email_verified=True).count()
    unverified_users = Profile.objects.filter(email_verified=False).count()
    
    # Recent registrations
    recent_users = User.objects.order_by('-date_joined')[:5]
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'verified_users': verified_users,
        'unverified_users': unverified_users,
        'recent_users': recent_users,
    }
    return render(request, 'admin/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_list(request):
    """Admin view to list all users"""
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    verification_filter = request.GET.get('verification', '')
    
    users = User.objects.all()
    
    # Apply search filter
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # Apply status filter
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)
    
    # Apply verification filter
    if verification_filter == 'verified':
        users = users.filter(profile__email_verified=True)
    elif verification_filter == 'unverified':
        users = users.filter(Q(profile__email_verified=False) | Q(profile__isnull=True))
    
    # Pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'verification_filter': verification_filter,
    }
    return render(request, 'admin/user_list.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_detail(request, user_id):
    """Admin view to view user details"""
    user = get_object_or_404(User, id=user_id)
    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        profile = None
    
    context = {
        'user_obj': user,
        'profile': profile,
    }
    return render(request, 'admin/user_detail.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_edit(request, user_id):
    """Admin view to edit user"""
    user = get_object_or_404(User, id=user_id)
    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        profile = None
    
    if request.method == 'POST':
        # Update user fields
        user.username = request.POST.get('username', user.username)
        user.email = request.POST.get('email', user.email)
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.is_active = request.POST.get('is_active') == 'on'
        user.is_staff = request.POST.get('is_staff') == 'on'
        user.is_superuser = request.POST.get('is_superuser') == 'on'
        user.save()
        
        # Update profile fields if profile exists
        if profile:
            profile.phone_number = request.POST.get('phone_number', profile.phone_number)
            profile.sex = request.POST.get('sex', profile.sex)
            profile.birthdate = request.POST.get('birthdate', profile.birthdate)
            profile.country = request.POST.get('country', profile.country)
            profile.region = request.POST.get('region', profile.region)
            profile.current_address = request.POST.get('current_address', profile.current_address)
            profile.email_verified = request.POST.get('email_verified') == 'on'
            if 'profile_pic' in request.FILES:
                profile.profile_pic = request.FILES['profile_pic']
            profile.save()
        
        messages.success(request, f'User {user.username} has been updated successfully.')
        return redirect('admin_user_detail', user_id=user.id)
    
    context = {
        'user_obj': user,
        'profile': profile,
    }
    return render(request, 'admin/user_edit.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_delete(request, user_id):
    """Admin view to delete user"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} has been deleted successfully.')
        return redirect('admin_user_list')
    
    context = {
        'user_obj': user,
    }
    return render(request, 'admin/user_delete.html', context)

@login_required
@user_passes_test(is_admin)
def admin_user_toggle_status(request, user_id):
    """Admin view to toggle user active status"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        user.is_active = not user.is_active
        user.save()
        status = 'activated' if user.is_active else 'deactivated'
        messages.success(request, f'User {user.username} has been {status} successfully.')
    
    return redirect('admin_user_detail', user_id=user.id)

@login_required
@user_passes_test(is_admin)
def admin_user_toggle_verification(request, user_id):
    """Admin view to toggle user email verification status"""
    try:
        profile = Profile.objects.get(user_id=user_id)
        profile.email_verified = not profile.email_verified
        profile.save()
        status = 'verified' if profile.email_verified else 'unverified'
        messages.success(request, f'User {profile.user.username} email has been {status} successfully.')
    except Profile.DoesNotExist:
        messages.error(request, 'Profile not found for this user.')
    
    return redirect('admin_user_detail', user_id=user_id)

@login_required
@user_passes_test(is_admin)
def admin_user_reset_password(request, user_id):
    """Admin view to reset user password"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match!')
        elif len(new_password) < 8:
            messages.error(request, 'Password must be at least 8 characters long!')
        else:
            user.set_password(new_password)
            user.save()
            messages.success(request, f'Password for user {user.username} has been reset successfully.')
            return redirect('admin_user_detail', user_id=user.id)
    
    context = {
        'user_obj': user,
    }
    return render(request, 'admin/user_reset_password.html', context)
