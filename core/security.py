from django.conf import settings


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        policy = getattr(settings, "SECURITY_CSP", None)
        if policy:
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
