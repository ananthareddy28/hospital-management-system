from django.contrib import admin
from .models import Doctor, Patient, Appointment, Prescription, Invoice


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialty', 'qualification', 'experience_years', 'consultation_fee', 'is_available']
    list_filter = ['specialty', 'is_available']
    search_fields = ['user__first_name', 'user__last_name', 'specialty', 'license_number']
    ordering = ['-created_at']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['user', 'blood_group', 'emergency_contact', 'created_at']
    list_filter = ['blood_group']
    search_fields = ['user__first_name', 'user__last_name', 'user__email']
    ordering = ['-created_at']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'appointment_date', 'appointment_time', 'status']
    list_filter = ['status', 'appointment_date']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'doctor__user__first_name']
    ordering = ['-appointment_date', '-appointment_time']


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['appointment', 'diagnosis', 'created_by', 'created_at']
    search_fields = ['appointment__patient__user__first_name', 'diagnosis']
    ordering = ['-created_at']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'appointment', 'amount', 'total_amount', 'status', 'due_date']
    list_filter = ['status', 'due_date']
    search_fields = ['invoice_number', 'appointment__patient__user__first_name']
    ordering = ['-created_at']
