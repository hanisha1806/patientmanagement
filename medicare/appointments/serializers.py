from rest_framework import serializers
from django.utils import timezone
from django.db.models import Q
from .models import Appointment, DoctorAvailability
from medicare.accounts.models import User
from medicare.accounts.serializers import UserSerializer
from datetime import datetime, timedelta, timezone as dt_timezone
from django.utils import timezone


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = DoctorAvailability
        fields = ['id','doctor','date','start_time','end_time','slot_duration']
        read_only_fields = ['doctor']

    def create(self, validated_data):
        validated_data['doctor'] = self.context['request'].user
        return super().create(validated_data)

class AppointmentSerializer(serializers.ModelSerializer):
    doctor = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(role='doctor'))
    patient = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = Appointment
        fields = ['id','doctor','patient','scheduled_time','duration_minutes','status','created_at']
        read_only_fields = ['patient','created_at']

    def validate(self, data):
        # If doctor/scheduled_time/duration are not provided (PATCH on status),
        # skip availability validation.
        if not all(k in data for k in ['doctor', 'scheduled_time', 'duration_minutes']):
            return data

        doctor = data['doctor']
        scheduled_time = data['scheduled_time']
        duration = data['duration_minutes']

        # Ensure timezone-aware
        if timezone.is_naive(scheduled_time):
            scheduled_time = timezone.make_aware(scheduled_time, dt_timezone.utc)
        data['scheduled_time'] = scheduled_time

        date = scheduled_time.date()
        avail_qs = DoctorAvailability.objects.filter(doctor=doctor, date=date)
        if not avail_qs.exists():
            raise serializers.ValidationError("Doctor is not available on this date.")

        ok = False
        for av in avail_qs:
            start_dt = datetime.combine(date, av.start_time).replace(tzinfo=dt_timezone.utc)
            end_dt = datetime.combine(date, av.end_time).replace(tzinfo=dt_timezone.utc)

            if start_dt <= scheduled_time and scheduled_time + timedelta(minutes=duration) <= end_dt:
                ok = True

        if not ok:
            raise serializers.ValidationError("Chosen time not within doctor's availability window.")

        return data

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['patient'] = user
        appt = super().create(validated_data)

        # trigger email via Celery
        from medicare.appointments.tasks import send_appointment_confirmation
        send_appointment_confirmation.delay(appt.id)
        return appt
