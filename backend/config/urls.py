from pathlib import Path
from django.contrib import admin
from django.http import FileResponse, Http404, JsonResponse
from django.urls import include, path

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"


def health_check(request):
    return JsonResponse(
        {
            "status": "ok",
            "service": "national-skills-backend",
            "version": "1.0.0-mvp",
            "architecture": "Modular Monolith (8 Apps) + FastAPI AI Service",
        }
    )


def serve_pwa_asset(request, filename="index.html"):
    target = (FRONTEND_DIR / filename).resolve()
    if not str(target).startswith(str(FRONTEND_DIR.resolve())) or not target.is_file():
        raise Http404("File not found")
    content_types = {
        ".html": "text/html; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".js": "application/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
    }
    response = FileResponse(
        open(target, "rb"),
        content_type=content_types.get(target.suffix.lower(), "application/octet-stream"),
    )
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response["X-Content-Type-Options"] = "nosniff"
    response["X-Frame-Options"] = "DENY"
    response["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response["Permissions-Policy"] = "geolocation=(), microphone=(), camera=(self)"
    return response


def serve_vendor_asset(request, filename):
    return serve_pwa_asset(request, filename=f"vendor/{filename}")


def serve_static_asset(request, filename):
    return serve_pwa_asset(request, filename=f"assets/{filename}")


urlpatterns = [
    path("", serve_pwa_asset, {"filename": "index.html"}, name="pwa-root"),
    path("index.html", serve_pwa_asset, {"filename": "index.html"}, name="pwa-index"),
    path("styles.css", serve_pwa_asset, {"filename": "styles.css"}, name="pwa-styles"),
    path("app.js", serve_pwa_asset, {"filename": "app.js"}, name="pwa-app-js"),
    path("app.compiled.js", serve_pwa_asset, {"filename": "app.compiled.js"}, name="pwa-app-compiled-js"),
    path("i18n_and_domains.js", serve_pwa_asset, {"filename": "i18n_and_domains.js"}, name="pwa-i18n-domains-js"),
    path("sw.js", serve_pwa_asset, {"filename": "sw.js"}, name="pwa-sw-js"),
    path("manifest.json", serve_pwa_asset, {"filename": "manifest.json"}, name="pwa-manifest"),
    path("vendor/<path:filename>", serve_vendor_asset, name="pwa-vendor"),
    path("assets/<path:filename>", serve_static_asset, name="pwa-assets"),
    path("admin/", admin.site.urls),
    path("health", health_check, name="root-health"),
    path("v1/health", health_check, name="v1-health"),
    path("api/v1/health", health_check, name="api-v1-health"),
    path("api/v1/", include("core.urls")),
]
