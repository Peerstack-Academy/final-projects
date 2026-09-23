from django.urls import re_path

from . import consumers

websocket_urlpatterns = [
    # Global feed: every copy status change across all branches.
    re_path(r"^ws/inventory/$", consumers.InventoryConsumer.as_asgi()),
    # Branch-scoped feed: only changes for one branch's copies (for a
    # rental-desk screen that only cares about its own inventory).
    re_path(r"^ws/inventory/branch/(?P<branch_id>[0-9a-f-]+)/$", consumers.InventoryConsumer.as_asgi()),
]
