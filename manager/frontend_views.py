"""
Frontend views for authentication and pages.
Handles HTML template rendering for user interface.
"""

from django.db import models
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()


def login_view(request):
    """Login page view."""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            auth_login(request, user)
            messages.success(request, f'Welcome back, {user.get_short_name()}!')
            return redirect('home')
        else:
            return render(request, 'login.html', {
                'error': 'Invalid email or password. Please try again.',
                'email': email
            })
    
    return render(request, 'login.html')


def register_view(request):
    """Registration page view."""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        full_name = request.POST.get('full_name', '')
        
        errors = {}
        
        # Validate passwords match
        if password != password_confirm:
            errors['password'] = ['Passwords do not match.']
        
        # Validate password strength
        try:
            validate_password(password)
        except ValidationError as e:
            errors['password'] = list(e.messages)
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            errors['email'] = ['This email is already registered.']
        
        if errors:
            return render(request, 'register.html', {
                'errors': errors,
                'email': email,
                'full_name': full_name
            })
        
        # Create user
        user = User.objects.create_user(
            email=email,
            password=password,
            full_name=full_name
        )
        
        # Auto-login after registration
        auth_login(request, user)
        messages.success(request, 'Account created successfully! Welcome to Cognitive PM.')
        return redirect('home')
    
    return render(request, 'register.html')


@login_required
def home_view(request):
    """Dashboard/home page view with project statistics."""
    from manager.project.models import Project, Task
    from manager.project.services import ProgressService
    
    user = request.user
    
    # Get user's projects
    projects = Project.objects.filter(
        models.Q(owner=user) | models.Q(members__user=user),
        is_deleted=False
    ).distinct()
    
    total_projects = projects.count()
    
    # Get tasks across all projects
    all_tasks = Task.objects.filter(
        models.Q(project__owner=user) | models.Q(project__members__user=user),
        project__is_deleted=False
    ).distinct()
    
    total_tasks = all_tasks.count()
    completed_tasks = all_tasks.filter(is_completed=True).count()
    active_tasks = all_tasks.filter(is_completed=False).count()
    
    # Get recent projects
    recent_projects = projects.order_by('-created_at')[:5]
    
    # Calculate progress for recent projects
    project_data = []
    for project in recent_projects:
        stats = ProgressService.get_progress_stats(project)
        project_data.append({
            'project': project,
            'progress': stats['progress_percentage'],
            'total_tasks': stats['total_tasks'],
            'completed_tasks': stats['completed_tasks'],
        })
    
    context = {
        'total_projects': total_projects,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'active_tasks': active_tasks,
        'recent_projects': project_data,
    }
    
    return render(request, 'home.html', context)


@login_required
def profile_view(request):
    """User profile page view."""
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '')
        
        request.user.full_name = full_name
        request.user.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    return render(request, 'profile.html')


@login_required
def change_password_view(request):
    """Change password handler."""
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        new_password_confirm = request.POST.get('new_password_confirm')
        
        errors = {}
        
        # Check old password
        if not request.user.check_password(old_password):
            errors['old_password'] = ['Current password is incorrect.']
        
        # Validate new passwords match
        if new_password != new_password_confirm:
            errors['password'] = ['New passwords do not match.']
        
        # Validate password strength
        try:
            validate_password(new_password, request.user)
        except ValidationError as e:
            errors['password'] = list(e.messages)
        
        if errors:
            return render(request, 'profile.html', {'errors': errors})
        
        # Change password
        request.user.set_password(new_password)
        request.user.save()
        
        # Re-login user
        auth_login(request, request.user)
        messages.success(request, 'Password changed successfully!')
        return redirect('profile')
    
    return redirect('profile')


def logout_view(request):
    """Logout handler."""
    auth_logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')
