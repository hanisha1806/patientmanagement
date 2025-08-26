from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from .models import Appointment, DoctorAvailability
from .serializers import AppointmentSerializer, DoctorAvailabilitySerializer
from medicare.accounts.permissions import IsDoctor, IsPatient

class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    throttle_scope = 'appointments'
    throttle_classes = [ScopedRateThrottle]

    def get_permissions(self):
        if self.action in ['create']:
            return [IsPatient()]
        elif self.action in ['list','retrieve','my']:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == 'doctor':
            return qs.filter(doctor=user)
        elif user.role == 'patient':
            return qs.filter(patient=user)
        return qs

    @action(detail=False, methods=['get'], url_path='my')
    def my(self, request):
        qs = self.get_queryset()
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        ser = self.get_serializer(qs, many=True)
        return Response(ser.data)

class DoctorAvailabilityViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorAvailabilitySerializer
    queryset = DoctorAvailability.objects.all()
    throttle_scope = 'availability'
    throttle_classes = [ScopedRateThrottle]

    def get_permissions(self):
        if self.action in ['create','update','partial_update','destroy','list','retrieve']:
            return [IsDoctor()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'doctor':
            return DoctorAvailability.objects.filter(doctor=user)
        return DoctorAvailability.objects.none()
