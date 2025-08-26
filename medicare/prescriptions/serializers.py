from rest_framework import serializers
from .models import Prescription, Medicine
from medicare.appointments.models import Appointment

class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = ['id','name','dosage','duration']

class PrescriptionSerializer(serializers.ModelSerializer):
    medicines = MedicineSerializer(many=True)
    appointment = serializers.PrimaryKeyRelatedField(queryset=Appointment.objects.all())

    class Meta:
        model = Prescription
        fields = ['id','appointment','doctor','patient','symptoms','diagnosis','medicines','created_at']
        read_only_fields = ['doctor','patient','created_at']

    def validate(self, attrs):
        appt = attrs['appointment']
        if appt.status != 'completed':
            raise serializers.ValidationError("Prescription can only be created for a completed appointment.")
        return attrs

    def create(self, validated_data):
        meds = validated_data.pop('medicines', [])
        request = self.context['request']
        user = request.user
        if user.role != 'doctor':
            raise serializers.ValidationError("Only doctors can create prescriptions.")
        validated_data['doctor'] = user
        validated_data['patient'] = validated_data['appointment'].patient
        rx = Prescription.objects.create(**validated_data)
        for m in meds:
            Medicine.objects.create(prescription=rx, **m)
        return rx
