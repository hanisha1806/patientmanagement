from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Appointment

@shared_task
def send_appointment_confirmation(appointment_id: int):
    try:
        appt = Appointment.objects.select_related('doctor','patient').get(id=appointment_id)
    except Appointment.DoesNotExist:
        return
    subject = "Appointment Confirmation"
    msg = (
        f"Hello {appt.patient.email},\n\n"
        f"Your appointment with Dr. {appt.doctor.email} is scheduled at {appt.scheduled_time} "
        f"for {appt.duration_minutes} minutes.\n\nThank you."
    )
    send_mail(subject, msg, settings.DEFAULT_FROM_EMAIL, [appt.patient.email], fail_silently=True)
