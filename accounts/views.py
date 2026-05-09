from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from .forms import RegisterForm, ProfileUpdateForm
from jobs.models import Job, JobApplication


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.first_name}! Account created successfully.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def dashboard_view(request):
    profile = request.user.profile
    context = {'profile': profile}

    if profile.is_recruiter():
        my_jobs = Job.objects.filter(recruiter=request.user).order_by('-created_at')
        total_applications = JobApplication.objects.filter(job__recruiter=request.user).count()
        pending_applications = JobApplication.objects.filter(
            job__recruiter=request.user, status='pending'
        ).count()
        context.update({
            'my_jobs': my_jobs[:5],
            'total_jobs': my_jobs.count(),
            'total_applications': total_applications,
            'pending_applications': pending_applications,
        })

    elif profile.is_jobseeker():
        applications = JobApplication.objects.filter(user=request.user).select_related('job').order_by('-applied_at')
        context.update({
            'applications': applications[:5],
            'total_applied': applications.count(),
            'accepted': applications.filter(status='accepted').count(),
            'pending': applications.filter(status='pending').count(),
        })

    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Update User model fields
            request.user.first_name = form.cleaned_data.get('first_name', request.user.first_name)
            request.user.last_name = form.cleaned_data.get('last_name', request.user.last_name)
            request.user.email = form.cleaned_data.get('email', request.user.email)
            request.user.save()
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })
    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})
