from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

# Custom registration form with role selection
from django import forms
from django.contrib.auth.forms import UserCreationForm

class CustomUserCreationForm(UserCreationForm):
    ROLE_CHOICES = [
        ('resident', 'Resident - Report and track issues'),
        ('admin', 'Administrator - Manage all reports and users'),
    ]
    
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.RadioSelect, label='Select your role')
    
    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Store role in user profile (using user profile or just a flag)
            if self.cleaned_data['role'] == 'admin':
                user.is_staff = True
                user.save()
        return user

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Please login to continue.')
            return redirect('role_based_login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def role_based_login(request):
    """Login page where users select their role before logging in"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')
        
        from django.contrib.auth import authenticate
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Check role matches
            if role == 'admin' and not user.is_staff:
                messages.error(request, '❌ This account is not an administrator. Please select "Resident" role.')
                return redirect('role_based_login')
            elif role == 'resident' and user.is_staff:
                messages.error(request, '❌ This account is an administrator. Please select "Administrator" role.')
                return redirect('role_based_login')
            
            login(request, user)
            
            # Redirect based on role
            if user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('user_dashboard')
        else:
            messages.error(request, '❌ Invalid username or password. Please try again.')
    
    return render(request, 'accounts/role_based_login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('role_based_login')