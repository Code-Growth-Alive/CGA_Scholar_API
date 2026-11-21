from django.urls import path

from .views import (
    CommitView,
    ImportDetailView,
    ImportListView,
    RowCorrectionView,
)

urlpatterns = [
    path("bulk/imports/", ImportListView.as_view(), name="bulk-import-list"),
    path("bulk/imports/<int:pk>/", ImportDetailView.as_view(), name="bulk-import-detail"),
    path("bulk/imports/<int:pk>/commit/", CommitView.as_view(), name="bulk-import-commit"),
    path(
        "bulk/imports/<int:pk>/rows/<int:row_number>/",
        RowCorrectionView.as_view(),
        name="bulk-import-row",
    ),
]
