from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomerSignupForm, OwnerSignupForm, LoginForm, ProfileUpdateForm


def signup_view(request):
    role = request.GET.get('role', 'customer')
    if request.method == 'POST':
        role = request.POST.get('role', 'customer')
        form = OwnerSignupForm(request.POST) if role == 'owner' else CustomerSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to FitFuel, {user.username}! 💪')
            return redirect('dashboard:owner_dashboard') if user.is_owner() else redirect('meals:home')
    else:
        form = OwnerSignupForm() if role == 'owner' else CustomerSignupForm()
    return render(request, 'accounts/signup.html', {'form': form, 'role': role})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:owner_dashboard') if request.user.is_owner() else redirect('meals:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}! 💪')
            return redirect('dashboard:owner_dashboard') if user.is_owner() else redirect('meals:home')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('meals:home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})
