import asyncio

from asgiref.sync import sync_to_async
from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase

from apps.inventory.models import MovieCopy
from apps.shared.test_utils import create_branch, create_movie_copy


class InventoryRealtimeSyncTests(TransactionTestCase):
    """
    Real end-to-end WebSocket verification (spec section 13: "Real-time
    inventory synchronization across branches"): connects an actual
    WebsocketCommunicator to the real ASGI application, performs a real
    database write through the exact same code path checkout/returns use,
    and asserts the broadcast that comes out the other side.

    Uses TransactionTestCase (not TestCase) because the async consumer's
    sync_to_async DB calls run on a different thread/connection than the
    test's main thread -- Django's regular TestCase wraps each test in an
    outer transaction on one connection, which isn't visible to that other
    thread and deadlocks against SQLite. This is the pattern Channels'
    own documentation recommends for DB-touching async tests.
    """

    def test_global_feed_receives_status_change(self):
        copy = create_movie_copy()

        async def scenario():
            from config.asgi import application

            communicator = WebsocketCommunicator(application, "/ws/inventory/")
            connected, _ = await communicator.connect()
            self.assertTrue(connected)

            await sync_to_async(self._set_status)(copy, MovieCopy.Status.DAMAGED)

            message = await asyncio.wait_for(communicator.receive_json_from(), timeout=5)
            self.assertEqual(message["event"], "copy_status_changed")
            self.assertEqual(message["status"], "DAMAGED")
            self.assertEqual(message["copy_id"], str(copy.id))

            await communicator.disconnect()

        asyncio.run(scenario())

    def test_branch_scoped_feed_only_receives_its_own_branch(self):
        branch_a = create_branch()
        branch_b = create_branch()
        copy_a = create_movie_copy(branch=branch_a)
        copy_b = create_movie_copy(branch=branch_b)

        async def scenario():
            from config.asgi import application

            communicator = WebsocketCommunicator(application, f"/ws/inventory/branch/{branch_a.id}/")
            connected, _ = await communicator.connect()
            self.assertTrue(connected)

            # A change on branch B's copy should NOT reach branch A's feed.
            await sync_to_async(self._set_status)(copy_b, MovieCopy.Status.DAMAGED)
            nothing_received = await communicator.receive_nothing(timeout=1)
            self.assertTrue(nothing_received)

            # A change on branch A's own copy should reach it.
            await sync_to_async(self._set_status)(copy_a, MovieCopy.Status.DAMAGED)
            message = await asyncio.wait_for(communicator.receive_json_from(), timeout=5)
            self.assertEqual(message["copy_id"], str(copy_a.id))

            await communicator.disconnect()

        asyncio.run(scenario())

    @staticmethod
    def _set_status(copy, status):
        copy.status = status
        copy.save(update_fields=["status"])
