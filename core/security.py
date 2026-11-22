from urllib.parse import urlsplit

from django.conf import settings
from django.middleware.security import SecurityMiddleware


def _swagger_content_security_policy(policy):
    directives = {}
    for directive in policy.split(";"):
        parts = directive.split()
        if parts:
            directives[parts[0]] = parts[1:]

    required_sources = {
        "script-src": ["'self'", "'unsafe-inline'", "https://cdn.jsdelivr.net"],
        "style-src": ["'self'", "'unsafe-inline'", "https://cdn.jsdelivr.net"],
        "img-src": ["'self'", "data:", "blob:", "https://cdn.jsdelivr.net"],
        "font-src": ["'self'", "data:", "https://cdn.jsdelivr.net"],
    }
    default_sources = directives.get("default-src", ["'self'"])
    for name, additions in required_sources.items():
        sources = directives.get(name, default_sources).copy()
        sources = [source for source in sources if source != "'none'"]
        directives[name] = list(dict.fromkeys([*sources, *additions]))

    return "; ".join(
        " ".join([name, *sources]) for name, sources in directives.items()
    )


class LocalhostAwareSecurityMiddleware(SecurityMiddleware):
    LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})

    def process_request(self, request):
        hostname = urlsplit(f"//{request.get_host()}").hostname
        if (
            self.redirect
            and hostname
            and hostname.lower() in self.LOCAL_HOSTS
            and not request.is_secure()
        ):
            return None
        return super().process_request(request)


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        policy = getattr(settings, "SECURITY_CSP", None)
        if policy:
            if request.path in {"/api/docs/", "/api/redoc/"}:
                policy = _swagger_content_security_policy(policy)
            header = (
                "Content-Security-Policy-Report-Only"
                if getattr(settings, "SECURITY_CSP_REPORT_ONLY", False)
                else "Content-Security-Policy"
            )
            response.setdefault(header, policy)
        response.setdefault(
            "Permissions-Policy",
            getattr(settings, "SECURITY_PERMISSIONS_POLICY", "camera=(), microphone=(), geolocation=()"),
        )
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        return response
