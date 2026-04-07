from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IbuHamilViewSet, PersalinanViewSet, LogHarianViewSet

# Router ini otomatis bikin URL kayak /api/ibu-hamil/
router = DefaultRouter()
router.register(r'ibu-hamil', IbuHamilViewSet)
router.register(r'persalinan', PersalinanViewSet)
router.register(r'log-harian', LogHarianViewSet)

urlpatterns = [
    path('', include(router.urls)),
]