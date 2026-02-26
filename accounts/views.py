from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView
from django.urls import reverse_lazy
from .forms import UserCreationForm, LoginForm
from .models import User
from hospital.models import Doctor, Patient


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('hospital:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                # Auto-create profile if it doesn't exist (for existing users)
                if user.role == 'doctor' and not hasattr(user, 'doctor_profile'):
                    Doctor.objects.create(
                        user=user,
                        specialty='General Medicine',
                        qualification='MD',
                        experience_years=0,
                        license_number=f'LIC-{user.id}',
                        consultation_fee=100,
                        bio='',
                        is_available=True
                    )
                    messages.info(request, 'Your doctor profile was created. Please update your details.')
                elif user.role == 'patient' and not hasattr(user, 'patient_profile'):
                    Patient.objects.create(
                        user=user,
                        blood_group='',
                        medical_history='',
                        allergies='',
                        emergency_contact='',
                        emergency_contact_name=''
                    )
                    messages.info(request, 'Your patient profile was created.')
                
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('hospital:dashboard')
            else:
                messages.error(request, 'Invalid username or password')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out successfully')
    return redirect('login')


class RegisterView(CreateView):
    """User registration view"""
    model = User
    form_class = UserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        user = self.object
        
        # Create Doctor or Patient profile based on role
        if user.role == 'doctor':
            Doctor.objects.create(
                user=user,
                specialty='General Medicine',
                qualification='MD',
                experience_years=0,
                license_number=f'LIC-{user.id}',
                consultation_fee=100,
                bio='',
                is_available=True
            )
            messages.success(self.request, 'Account created successfully! Please complete your doctor profile. Please login.')
        elif user.role == 'patient':
            Patient.objects.create(
                user=user,
                blood_group='',
                medical_history='',
                allergies='',
                emergency_contact='',
                emergency_contact_name=''
            )
            messages.success(self.request, 'Account created successfully! Please login.')
        else:
            messages.success(self.request, 'Account created successfully! Please login.')
        
        return response


@login_required
def dashboard(request):
    """Dashboard view based on user role"""
    return redirect('hospital:dashboard')
