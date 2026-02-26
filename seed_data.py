"""
Seed script to create sample data for the Hospital Management System
"""
import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hms_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import User
from hospital.models import Doctor, Patient, Appointment, Prescription, Invoice

def create_users():
    """Create admin, doctors and patients"""
    print("Creating users...")
    
    # Create Admin
    admin, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@hms.com',
            'first_name': 'System',
            'last_name': 'Admin',
            'role': 'admin',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    if created:
        admin.set_password('admin')
        admin.save()
        print("Admin created: admin / admin")
    
    # Doctor professions
    specialties = [
        'Cardiology', 'Dermatology', 'Neurology', 'Orthopedics', 
        'Pediatrics', 'Psychiatry', 'General Medicine', 'Ophthalmology',
        'ENT', 'Gynecology'
    ]
    
    # Create 33 Doctors
    doctor_names = [
        ('John', 'Smith'), ('Michael', 'Johnson'), ('David', 'Williams'), 
        ('James', 'Brown'), ('Robert', 'Jones'), ('William', 'Garcia'),
        ('Richard', 'Miller'), ('Thomas', 'Davis'), ('Charles', 'Rodriguez'),
        ('Daniel', 'Martinez'), ('Matthew', 'Hernandez'), ('Anthony', 'Lopez'),
        ('Mark', 'Gonzalez'), ('Donald', 'Wilson'), ('Steven', 'Anderson'),
        ('Paul', 'Taylor'), ('Andrew', 'Thomas'), ('Joshua', 'Jackson'),
        ('Kenneth', 'White'), ('Kevin', 'Harris'), ('Brian', 'Sanchez'),
        ('George', 'Clark'), ('Timothy', 'Ramirez'), ('Ronald', 'Lewis'),
        ('Edward', 'Robinson'), ('Jason', 'Walker'), ('Jeffrey', 'Young'),
        ('Ryan', 'Allen'), ('Gary', 'King'), ('Eric', 'Wright'),
        ('Larry', 'Scott'), ('Justin', 'Green'), ('Brandon', 'Baker')
    ]
    
    doctors = []
    for i, (first, last) in enumerate(doctor_names):
        username = f'dr{first.lower()}{last.lower()}'
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{first.lower()}.{last.lower()}@hms.com',
                'first_name': first,
                'last_name': last,
                'role': 'doctor',
            }
        )
        if created:
            user.set_password('doctor')
            user.save()
        
        doctor, created = Doctor.objects.get_or_create(
            user=user,
            defaults={
                'specialty': specialties[i % len(specialties)],
                'qualification': 'MD, ' + specialties[i % len(specialties)],
                'experience_years': random.randint(5, 25),
                'license_number': f'LIC-{1000 + i}',
                'consultation_fee': Decimal(random.randint(50, 200)),
                'bio': f'Experienced {specialties[i % len(specialties)]} specialist.',
                'is_available': True,
            }
        )
        doctors.append(doctor)
    
    print(f"Created {len(doctors)} doctors")
    
    # Create 20 Patients
    patient_names = [
        ('Alice', 'Johnson'), ('Bob', 'Williams'), ('Carol', 'Brown'), 
        ('Diana', 'Davis'), ('Edward', 'Miller'), ('Emma', 'Wilson'),
        ('Frank', 'Moore'), ('Grace', 'Taylor'), ('Henry', 'Anderson'),
        ('Ivy', 'Thomas'), ('Jack', 'Jackson'), ('Kate', 'White'),
        ('Leo', 'Harris'), ('Mary', 'Martin'), ('Nick', 'Thompson'),
        ('Olivia', 'Garcia'), ('Peter', 'Martinez'), ('Quinn', 'Robinson'),
        ('Rachel', 'Clark'), ('Sam', 'Lewis')
    ]
    
    patients = []
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    
    for i, (first, last) in enumerate(patient_names):
        username = f'patient{first.lower()}{last.lower()}'
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{first.lower()}.{last.lower()}@email.com',
                'first_name': first,
                'last_name': last,
                'role': 'patient',
                'date_of_birth': datetime.now().date() - timedelta(days=random.randint(7300, 25000)),
            }
        )
        if created:
            user.set_password('patient')
            user.save()
        
        patient, created = Patient.objects.get_or_create(
            user=user,
            defaults={
                'blood_group': random.choice(blood_groups),
                'medical_history': 'No significant medical history',
                'allergies': 'None known',
                'emergency_contact': f'555-{1000 + i:04d}',
                'emergency_contact_name': f'{first} Parent',
            }
        )
        patients.append(patient)
    
    print(f"Created {len(patients)} patients")
    
    return doctors, patients

def create_appointments(doctors, patients):
    """Create appointments"""
    print("Creating appointments...")
    
    appointments = []
    statuses = ['pending', 'confirmed', 'completed', 'cancelled']
    
    # Create 40 appointments for prescriptions
    for i in range(40):
        patient = patients[i % len(patients)]
        doctor = doctors[i % len(doctors)]
        
        # Most appointments completed for prescriptions
        if i < 30:
            date = datetime.now().date() - timedelta(days=random.randint(1, 60))
            status = 'completed'
        elif i < 35:
            date = datetime.now().date() - timedelta(days=random.randint(1, 30))
            status = random.choice(['confirmed', 'pending'])
        else:
            date = datetime.now().date() + timedelta(days=random.randint(1, 14))
            status = random.choice(['pending', 'confirmed'])
        
        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=date,
            appointment_time=datetime.now().time(),
            reason=f'Consultation for {doctor.specialty}',
            status=status,
        )
        appointments.append(appointment)
    
    print(f"Created {len(appointments)} appointments")
    return appointments

def create_prescriptions(appointments):
    """Create prescriptions"""
    print("Creating prescriptions...")
    
    medicines_list = [
        'Paracetamol 500mg, Amoxicillin 250mg',
        'Aspirin 75mg, Metformin 500mg',
        'Omeprazole 20mg, Domperidone 10mg',
        'Cetirizine 10mg, Montelukast 10mg',
        'Metformin 500mg, Glipizide 5mg',
        'Amlodipine 5mg, Atenolol 50mg',
        'Losartan 50mg, Hydrochlorothiazide 12.5mg',
        'Azithromycin 250mg, Ibuprofen 400mg',
        'Vitamin D3 1000IU, Calcium 500mg',
        'Pantoprazole 40mg, Domperidone 10mg',
        'Naproxen 250mg, Ranitidine 150mg',
        'Diclofenac 50mg, Omeprazole 20mg',
        'Prednisolone 10mg, Pantoprazole 40mg',
        'Ciprofloxacin 500mg, Metronidazole 400mg',
        'Doxycycline 100mg, Ibuprofen 400mg',
    ]
    
    prescriptions = []
    admin_user = User.objects.filter(role='admin').first()
    
    # Create 30 prescriptions from completed appointments
    completed_appointments = [a for a in appointments if a.status == 'completed'][:30]
    
    for i, appointment in enumerate(completed_appointments):
        prescription = Prescription.objects.create(
            appointment=appointment,
            diagnosis=f'Common {appointment.doctor.specialty} condition',
            symptoms='As per patient complaint',
            medicines=medicines_list[i % len(medicines_list)],
            dosage='As per prescription',
            instructions='Take after meals',
            created_by=admin_user or appointment.doctor.user,
        )
        prescriptions.append(prescription)
    
    print(f"Created {len(prescriptions)} prescriptions")
    return prescriptions

def create_invoices(appointments):
    """Create invoices"""
    print("Creating invoices...")
    
    invoices = []
    statuses = ['pending', 'paid', 'overdue']
    
    # Create invoices for all completed appointments
    completed_appointments = [a for a in appointments if a.status == 'completed']
    
    for i, appointment in enumerate(completed_appointments):
        # Make some invoices unpaid (pending or overdue)
        if i < 10:
            status = 'paid'
        elif i < 20:
            status = 'pending'
        else:
            status = 'overdue'
        
        due_date = datetime.now().date() + timedelta(days=7)
        
        invoice = Invoice.objects.create(
            appointment=appointment,
            amount=appointment.doctor.consultation_fee,
            tax=Decimal('0'),
            discount=Decimal('0'),
            status=status,
            due_date=due_date,
        )
        invoices.append(invoice)
    
    print(f"Created {len(invoices)} invoices")
    return invoices

def main():
    print("=" * 50)
    print("Seeding Hospital Management System Data")
    print("=" * 50)
    
    # Clear existing data - delete in correct order
    print("\nClearing existing data...")
    Invoice.objects.all().delete()
    Prescription.objects.all().delete()
    Appointment.objects.all().delete()
    Patient.objects.all().delete()
    Doctor.objects.all().delete()
    
    # Delete users but keep admin
    User.objects.filter(is_superuser=False).delete()
    
    # Create data
    doctors, patients = create_users()
    appointments = create_appointments(doctors, patients)
    prescriptions = create_prescriptions(appointments)
    invoices = create_invoices(appointments)
    
    print("\n" + "=" * 50)
    print("Data seeding completed!")
    print("=" * 50)
    print("\nLogin Credentials:")
    print("Admin: admin / admin")
    print("Doctor: drjohnsmith / doctor")
    print("Patient: patientalicejohnson / patient")
    print("\nNote: There are 33 doctors and 20 patients created.")
    print("For full list, check the database.")

if __name__ == '__main__':
    main()
