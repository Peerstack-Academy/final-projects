"""
Broadcasts a MovieCopy's new status to any connected WebSocket clients
whenever it changes — the trigger for the real-time sync feature in
consumers.py. Uses a plain post_save signal rather than overriding
.save() everywhere a copy's status might change (checkout, reservation,
return processing, admin set-status), so every code path is covered
automatically without each of them needing to remember to broadcast.
"""
import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models.signals import post_save
from django.dispatch import receiver

from .consumers import InventoryGroups
from .models import MovieCopy

logger = logging.getLogger("movie_rental")


@receiver(post_save, sender=MovieCopy)
def broadcast_copy_status_change(sender, instance, created, **kwargs):
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return  # channel layer not configured (e.g. in a settings profile without Redis) -- skip silently

    payload = {
        "type": "copy.status.changed",  # routes to InventoryConsumer.copy_status_changed
        "copy_id": str(instance.id),
        "movie_id": str(instance.movie_id),
        "movie_title": instance.movie.title,
        "branch_id": str(instance.branch_id) if instance.branch_id else None,
        "status": instance.status,
    }

    try:
        async_to_sync(channel_layer.group_send)(InventoryGroups.GLOBAL, payload)
        if instance.branch_id:
            async_to_sync(channel_layer.group_send)(InventoryGroups.branch(instance.branch_id), payload)
    except Exception:
        # Real-time sync is a UX enhancement, not a correctness requirement
        # (Postgres remains authoritative) -- never let a broadcast failure
        # break the actual database write that already succeeded.
        logger.warning("Failed to broadcast inventory update for copy %s", instance.id, exc_info=True)
