import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

from channels.auth import AuthMiddlewareStack  # noqa: E402
from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402
from django.core.asgi import get_asgi_application  # noqa: E402

# get_asgi_application() must run before importing anything that touches
# Django models (routing modules import consumers, which import models),
# otherwise Django raises AppRegistryNotReady.
django_asgi_app = get_asgi_application()

from apps.inventory.routing import websocket_urlpatterns  # noqa: E402

application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": AuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
    }
)
