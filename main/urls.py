from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from django.views.generic import RedirectView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

def home(request):
    """Page d'accueil : nom de l'application, logos et informations de déploiement."""
    from django.shortcuts import render
    from django.utils import timezone

    from saas.views import app_info

    return render(
        request,
        "home.html",
        {"app": app_info(request), "year": timezone.localdate().year},
    )


urlpatterns = [
    path("", home, name="home"),
    # API (sans version : /api/...)
    path("api/", include("core.urls")),
    path("api/", include("saas.urls")),
    path("api/", include("academic.urls")),
    path("api/", include("attendance.urls")),
    path("api/", include("fees.urls")),
    path("api/", include("treasury.urls")),
    path("api/", include("payroll.urls")),
    path("api/", include("sync.urls")),
    path("api/", include("bulk.urls")),
    # OpenAPI / Swagger
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Rétrocompatibilité : les anciens liens /api/v1/... redirigent vers /api/...
    path(
        "api/v1/<path:rest>",
        RedirectView.as_view(url="/api/%(rest)s", permanent=False),
        name="api-legacy",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    from django.urls import re_path
    from django.views.static import serve

    def media(request, path):
        """Fichiers téléversés servis par Django (pas de serveur dédié sur cPanel)."""
        return serve(request, path, document_root=settings.MEDIA_ROOT)

    urlpatterns += [
        re_path(r"^%s(?P<path>.*)$" % settings.MEDIA_URL.lstrip("/"), media, name="media"),
    ]
