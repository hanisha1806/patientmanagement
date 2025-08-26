from django.contrib import admin
from .models import User, DoctorProfile, PatientProfile

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email","role","is_active","is_staff")
    search_fields = ("email",)

admin.site.register(DoctorProfile)
admin.site.register(PatientProfile)
