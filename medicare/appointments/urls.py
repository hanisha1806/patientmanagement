from rest_framework.routers import DefaultRouter
from .views import AppointmentViewSet, DoctorAvailabilityViewSet

router = DefaultRouter()
router.register(r'appointments', AppointmentViewSet, basename='appointments')
router.register(r'availability', DoctorAvailabilityViewSet, basename='availability')

urlpatterns = router.urls
