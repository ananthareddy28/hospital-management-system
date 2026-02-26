from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'hospital'

urlpatterns = [
    path('', RedirectView.as_view(url='/accounts/login/', permanent=False), name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('appointments/', views.patient_appointments, name='patient_appointments'),
    path('appointments/book/', views.book_appointment, name='book_appointment'),
    path('appointments/<int:appointment_id>/', views.appointment_detail, name='appointment_detail'),
    path('appointments/<int:appointment_id>/update/', views.update_appointment_status, name='update_appointment_status'),
    path('appointments/<int:appointment_id>/prescription/', views.create_prescription, name='create_prescription'),
    path('prescriptions/', views.patient_prescriptions, name='patient_prescriptions'),
    path('invoices/', views.patient_invoices, name='patient_invoices'),
    path('invoices/<int:invoice_id>/update/', views.update_invoice_status, name='update_invoice_status'),
    path('doctor/appointments/', views.doctor_appointments, name='doctor_appointments'),
]
