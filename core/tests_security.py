from django.http import HttpResponse
from django.test import Client, RequestFactory, SimpleTestCase, override_settings

from core.security import LocalhostAwareSecurityMiddleware, SecurityHeadersMiddleware


@override_settings(
    ALLOWED_HOSTS=["localhost", "127.0.0.1", "[::1]", "school.example.test"],
    SECURE_HSTS_SECONDS=0,
    SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO", "https"),
    SECURE_SSL_REDIRECT=True,
)
class LocalhostAwareSecurityMiddlewareTests(SimpleTestCase):
    def setUp(self):
        self.middleware = LocalhostAwareSecurityMiddleware(
            lambda request: HttpResponse("ok")
        )
        self.factory = RequestFactory()

    def test_localhost_remains_accessible_over_http(self):
        for host in ("localhost:8000", "127.0.0.1:8000", "[::1]:8000"):
            with self.subTest(host=host):
                request = self.factory.get("/api/", HTTP_HOST=host)
                response = self.middleware(request)
                self.assertEqual(response.status_code, 200)

    def test_non_localhost_http_redirects_to_https(self):
        request = self.factory.get(
            "/api/", HTTP_HOST="school.example.test", secure=False
        )
        response = self.middleware(request)
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "https://school.example.test/api/")

    def test_forwarded_https_request_does_not_redirect(self):
        request = self.factory.get(
            "/api/",
            HTTP_HOST="school.example.test",
            HTTP_X_FORWARDED_PROTO="https",
        )
        response = self.middleware(request)
        self.assertEqual(response.status_code, 200)


@override_settings(
    ALLOWED_HOSTS=["localhost"],
    SECURITY_CSP=(
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "img-src 'self'; font-src 'self'; connect-src 'self'"
    ),
    SECURITY_CSP_REPORT_ONLY=False,
)
class SwaggerContentSecurityPolicyTests(SimpleTestCase):
    def test_swagger_assets_are_allowed_only_on_docs_route(self):
        middleware = SecurityHeadersMiddleware(lambda request: HttpResponse("ok"))
        for path in ("/api/docs/", "/api/redoc/"):
            with self.subTest(path=path):
                docs_response = middleware(RequestFactory().get(path))
                docs_policy = docs_response["Content-Security-Policy"]
                self.assertIn("https://cdn.jsdelivr.net", docs_policy)
                self.assertIn("'unsafe-inline'", docs_policy)

        api_response = middleware(RequestFactory().get("/api/"))
        api_policy = api_response["Content-Security-Policy"]
        self.assertNotIn("https://cdn.jsdelivr.net", api_policy)
        self.assertNotIn("'unsafe-inline'", api_policy)

    def test_swagger_page_renders_assets_with_its_csp(self):
        response = Client(HTTP_HOST="localhost").get("/api/docs/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "swagger-ui-bundle.js")
        self.assertIn(
            "https://cdn.jsdelivr.net",
            response["Content-Security-Policy"],
        )
