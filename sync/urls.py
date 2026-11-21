from django.urls import path

from .views import (
    BatchHistoryView,
    ChangesView,
    DeviceView,
    StatusView,
    UploadView,
)

urlpatterns = [
    path("sync/devices/", DeviceView.as_view(), name="sync-device-list"),
    path("sync/changes/", ChangesView.as_view(), name="sync-changes"),
    path("sync/status/", StatusView.as_view(), name="sync-status"),
    path("sync/upload/", UploadView.as_view(), name="sync-upload"),
    path("sync/batches/", BatchHistoryView.as_view(), name="sync-batch-list"),
]
