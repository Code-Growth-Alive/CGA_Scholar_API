from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import SchoolViewSet, SchoolYearViewSet, SchoolClassViewSet

app_name = "schools"

router = DefaultRouter()
router.register("schools", SchoolViewSet)
router.register("years", SchoolYearViewSet)
router.register("classes", SchoolClassViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
