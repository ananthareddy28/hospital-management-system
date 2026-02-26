from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Sum, Q
from django.core.cache import cache
from datetime import datetime, timedelta
from .models import Doctor, Patient, Appointment, Prescription, Invoice
from accounts.models import User


@login_required
def dashboard(request):
    """Main dashboard view based on user role"""
    if request.user.is_admin:
        return admin_dashboard(request)
    elif request.user.is_doctor:
        # Check if doctor profile exists, create if not
        if not hasattr(request.user, 'doctor_profile'):
            Doctor.objects.get_or_create(
                user=request.user,
                defaults={
                    'specialty': 'General Medicine',
                    'qualification': 'MD',
                    'experience_years': 0,
                    'license_number': f'LIC-{request.user.id}',
                    'consultation_fee': 100,
                    'is_available': True,
                }
            )
        return doctor_dashboard(request)
    elif request.user.is_patient:
        # Check if patient profile exists, create if not
        if not hasattr(request.user, 'patient_profile'):
            Patient.objects.get_or_create(
                user=request.user,
                defaults={
                    'blood_group': '',
                    'medical_history': '',
                    'allergies': '',
                    'emergency_contact': '',
                    'emergency_contact_name': '',
                }
            )
        return patient_dashboard(request)
    return redirect('login')


@login_required
def admin_dashboard(request):
    """Admin dashboard with statistics"""
    stats = cache.get('admin_dashboard_stats')
    if not stats:
        total_patients = Patient.objects.count()
        total_doctors = Doctor.objects.count()
        total_appointments = Appointment.objects.count()
        total_revenue = Invoice.objects.filter(status='paid').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        pending_invoices = Invoice.objects.filter(status='pending').count()
        completed_appointments = Appointment.objects.filter(status='completed').count()
        recent_appointments = Appointment.objects.select_related('patient__user', 'doctor__user').order_by('-created_at')[:5]
        recent_invoices = Invoice.objects.select_related('appointment__patient__user').order_by('-created_at')[:5]
        stats = {
            'total_patients': total_patients,
            'total_doctors': total_doctors,
            'total_appointments': total_appointments,
            'total_revenue': total_revenue,
            'pending_invoices': pending_invoices,
            'completed_appointments': completed_appointments,
            'recent_appointments': recent_appointments,
            'recent_invoices': recent_invoices,
        }
        cache.set('admin_dashboard_stats', stats, 300)
    return render(request, 'hospital/admin_dashboard.html', stats)


@login_required
def doctor_dashboard(request):
    """Doctor dashboard with their statistics"""
    doctor = get_object_or_404(Doctor, user=request.user)
    total_appointments = Appointment.objects.filter(doctor=doctor).count()
    today_appointments = Appointment.objects.filter(doctor=doctor, appointment_date=datetime.now().date()).count()
    completed_appointments = Appointment.objects.filter(doctor=doctor, status='completed').count()
    pending_appointments = Appointment.objects.filter(doctor=doctor, status='pending').count()
    recent_appointments = Appointment.objects.filter(doctor=doctor).select_related('patient__user').order_by('-appointment_date', '-appointment_time')[:5]
    context = {
        'doctor': doctor,
        'total_appointments': total_appointments,
        'today_appointments': today_appointments,
        'completed_appointments': completed_appointments,
        'pending_appointments': pending_appointments,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'hospital/doctor_dashboard.html', context)


@login_required
def patient_dashboard(request):
    """Patient dashboard with their information"""
    patient = get_object_or_404(Patient, user=request.user)
    total_appointments = Appointment.objects.filter(patient=patient).count()
    upcoming_appointments = Appointment.objects.filter(patient=patient, appointment_date__gte=datetime.now().date()).count()
    completed_appointments = Appointment.objects.filter(patient=patient, status='completed').count()
    recent_appointments = Appointment.objects.filter(patient=patient).select_related('doctor__user').order_by('-appointment_date', '-appointment_time')[:5]
    pending_invoices = Invoice.objects.filter(appointment__patient=patient, status='pending').count()
    context = {
        'patient': patient,
        'total_appointments': total_appointments,
        'upcoming_appointments': upcoming_appointments,
        'completed_appointments': completed_appointments,
        'recent_appointments': recent_appointments,
        'pending_invoices': pending_invoices,
    }
    return render(request, 'hospital/patient_dashboard.html', context)


@login_required
def doctor_list(request):
    """List all doctors"""
    doctors = Doctor.objects.select_related('user').filter(is_available=True)
    specialty = request.GET.get('specialty')
    if specialty:
        doctors = doctors.filter(specialty=specialty)
    specialties = Doctor.objects.values_list('specialty', flat=True).distinct()
    paginator = Paginator(doctors, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/doctor_list.html', {'page_obj': page_obj, 'specialties': specialties, 'selected_specialty': specialty})


@login_required
def doctor_appointments(request):
    """Doctor's appointment list"""
    doctor = get_object_or_404(Doctor, user=request.user)
    appointments = Appointment.objects.filter(doctor=doctor).select_related('patient__user')
    status = request.GET.get('status')
    if status:
        appointments = appointments.filter(status=status)
    date = request.GET.get('date')
    if date:
        appointments = appointments.filter(appointment_date=date)
    appointments = appointments.order_by('-appointment_date', '-appointment_time')
    paginator = Paginator(appointments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/doctor_appointments.html', {'page_obj': page_obj, 'doctor': doctor})


@login_required
def appointment_detail(request, appointment_id):
    """View appointment details"""
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.user.is_patient and appointment.patient.user != request.user:
        messages.error(request, 'You do not have permission to view this appointment')
        return redirect('dashboard')
    if request.user.is_doctor:
        doctor = get_object_or_404(Doctor, user=request.user)
        if appointment.doctor != doctor:
            messages.error(request, 'You do not have permission to view this appointment')
            return redirect('dashboard')
    return render(request, 'hospital/appointment_detail.html', {'appointment': appointment})


@login_required
def create_prescription(request, appointment_id):
    """Create prescription for an appointment"""
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if not request.user.is_doctor:
        messages.error(request, 'Only doctors can create prescriptions')
        return redirect('dashboard')
    doctor = get_object_or_404(Doctor, user=request.user)
    if appointment.doctor != doctor:
        messages.error(request, 'You can only prescribe for your own appointments')
        return redirect('dashboard')
    if hasattr(appointment, 'prescription'):
        messages.error(request, 'Prescription already exists for this appointment')
        return redirect('appointment_detail', appointment_id=appointment.id)
    if request.method == 'POST':
        diagnosis = request.POST.get('diagnosis')
        symptoms = request.POST.get('symptoms')
        medicines = request.POST.get('medicines')
        dosage = request.POST.get('dosage')
        instructions = request.POST.get('instructions')
        follow_up_date = request.POST.get('follow_up_date')
        prescription = Prescription.objects.create(appointment=appointment, diagnosis=diagnosis, symptoms=symptoms, medicines=medicines, dosage=dosage, instructions=instructions, created_by=request.user)
        if follow_up_date:
            prescription.follow_up_date = follow_up_date
            prescription.save()
        messages.success(request, 'Prescription created successfully')
        return redirect('appointment_detail', appointment_id=appointment.id)
    return render(request, 'hospital/create_prescription.html', {'appointment': appointment})


@login_required
def book_appointment(request):
    """Book a new appointment"""
    if not request.user.is_patient:
        messages.error(request, 'Only patients can book appointments')
        return redirect('dashboard')
    patient = get_object_or_404(Patient, user=request.user)
    doctors = Doctor.objects.filter(is_available=True).select_related('user')
    specialty = request.GET.get('specialty')
    if specialty:
        doctors = doctors.filter(specialty=specialty)
    specialties = Doctor.objects.values_list('specialty', flat=True).distinct()
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        appointment_date = request.POST.get('appointment_date')
        appointment_time = request.POST.get('appointment_time')
        reason = request.POST.get('reason')
        doctor = get_object_or_404(Doctor, id=doctor_id)
        appointment = Appointment.objects.create(patient=patient, doctor=doctor, appointment_date=appointment_date, appointment_time=appointment_time, reason=reason)
        messages.success(request, 'Appointment booked successfully!')
        return redirect('appointment_detail', appointment_id=appointment.id)
    return render(request, 'hospital/book_appointment.html', {'doctors': doctors, 'specialties': specialties})


@login_required
def patient_appointments(request):
    """List patient's appointments"""
    patient = get_object_or_404(Patient, user=request.user)
    appointments = Appointment.objects.filter(patient=patient).select_related('doctor__user')
    status = request.GET.get('status')
    if status:
        appointments = appointments.filter(status=status)
    appointments = appointments.order_by('-appointment_date', '-appointment_time')
    paginator = Paginator(appointments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/patient_appointments.html', {'page_obj': page_obj})


@login_required
def patient_prescriptions(request):
    """List patient's prescriptions"""
    patient = get_object_or_404(Patient, user=request.user)
    prescriptions = Prescription.objects.filter(appointment__patient=patient).select_related('appointment__doctor__user', 'created_by').order_by('-created_at')
    paginator = Paginator(prescriptions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/patient_prescriptions.html', {'page_obj': page_obj})


@login_required
def patient_invoices(request):
    """List patient's invoices"""
    patient = get_object_or_404(Patient, user=request.user)
    invoices = Invoice.objects.filter(appointment__patient=patient).select_related('appointment__doctor__user').order_by('-created_at')
    status = request.GET.get('status')
    if status:
        invoices = invoices.filter(status=status)
    paginator = Paginator(invoices, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/patient_invoices.html', {'page_obj': page_obj})


@login_required
def admin_patients(request):
    """List all patients (Admin only)"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    patients = Patient.objects.select_related('user').order_by('-created_at')
    search = request.GET.get('search')
    if search:
        patients = patients.filter(Q(user__first_name__icontains=search) | Q(user__last_name__icontains=search) | Q(user__email__icontains=search))
    paginator = Paginator(patients, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/admin_patients.html', {'page_obj': page_obj})


@login_required
def admin_appointments(request):
    """List all appointments (Admin only)"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    appointments = Appointment.objects.select_related('patient__user', 'doctor__user').order_by('-appointment_date', '-appointment_time')
    status = request.GET.get('status')
    date = request.GET.get('date')
    doctor_id = request.GET.get('doctor')
    if status:
        appointments = appointments.filter(status=status)
    if date:
        appointments = appointments.filter(appointment_date=date)
    if doctor_id:
        appointments = appointments.filter(doctor_id=doctor_id)
    paginator = Paginator(appointments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/admin_appointments.html', {'page_obj': page_obj})


@login_required
def admin_invoices(request):
    """List all invoices (Admin only)"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    invoices = Invoice.objects.select_related('appointment__patient__user', 'appointment__doctor__user').order_by('-created_at')
    status = request.GET.get('status')
    if status:
        invoices = invoices.filter(status=status)
    total_pending = invoices.filter(status='pending').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_paid = invoices.filter(status='paid').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    paginator = Paginator(invoices, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'hospital/admin_invoices.html', {'page_obj': page_obj, 'total_pending': total_pending, 'total_paid': total_paid})


@login_required
def update_appointment_status(request, appointment_id):
    """Update appointment status"""
    if not request.user.is_admin and not request.user.is_doctor:
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        appointment.status = status
        appointment.save()
        if status == 'completed' and not hasattr(appointment, 'invoice'):
            Invoice.objects.create(appointment=appointment, amount=appointment.doctor.consultation_fee, tax=0, discount=0, due_date=datetime.now().date() + timedelta(days=7))
            cache.delete('admin_dashboard_stats')
        messages.success(request, f'Appointment status updated to {status}')
    return redirect('appointment_detail', appointment_id=appointment.id)


@login_required
def update_invoice_status(request, invoice_id):
    """Update invoice status"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        payment_method = request.POST.get('payment_method', '')
        invoice.status = status
        if payment_method:
            invoice.payment_method = payment_method
        if status == 'paid':
            invoice.payment_date = datetime.now().date()
        invoice.save()
        cache.delete('admin_dashboard_stats')
        messages.success(request, f'Invoice status updated to {status}')
    return redirect('admin_invoices')
