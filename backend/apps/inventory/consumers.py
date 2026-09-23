"""
WebSocket consumer broadcasting live MovieCopy availability changes (spec
section 13: "Real-time inventory synchronization across branches").

PostgreSQL is still the single source of truth for a copy's actual
status — this consumer only pushes change *notifications* to already
-connected clients (e.g. an open catalog page) so their view of
availability updates instantly instead of requiring a manual refresh or
polling loop. Two groups are used: one broadcasting every change
system-wide, and one scoped per branch for staff/desk clients who only
care about their own branch's inventory.
"""
from channels.generic.websocket import AsyncJsonWebsocketConsumer


class InventoryGroups:
    """Single source of truth for channel-layer group names, shared by the
    consumer (subscribes) and the signal handler (publishes)."""

    GLOBAL = "inventory_updates"

    @staticmethod
    def branch(branch_id):
        return f"inventory_branch_{branch_id}"


class InventoryConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.branch_id = self.scope["url_route"]["kwargs"].get("branch_id")
        if self.branch_id:
            # Branch-scoped connection: only that branch's changes, never the global feed.
            await self.channel_layer.group_add(InventoryGroups.branch(self.branch_id), self.channel_name)
        else:
            # Global connection: every branch's changes.
            await self.channel_layer.group_add(InventoryGroups.GLOBAL, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if self.branch_id:
            await self.channel_layer.group_discard(InventoryGroups.branch(self.branch_id), self.channel_name)
        else:
            await self.channel_layer.group_discard(InventoryGroups.GLOBAL, self.channel_name)

    # Handler name must match the "type" key used in group_send (with . -> _).
    async def copy_status_changed(self, event):
        await self.send_json(
            {
                "event": "copy_status_changed",
                "copy_id": event["copy_id"],
                "movie_id": event["movie_id"],
                "movie_title": event["movie_title"],
                "branch_id": event["branch_id"],
                "status": event["status"],
            }
        )
