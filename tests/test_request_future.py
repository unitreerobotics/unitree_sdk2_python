import unittest

from unitree_sdk2py.rpc.request_future import RequestFuture, RequestFutureQueue


class RequestFutureQueueTest(unittest.TestCase):
    def test_remove_releases_only_requested_future(self):
        queue = RequestFutureQueue()
        first, second = RequestFuture(), RequestFuture()
        queue.Set(101, first)
        queue.Set(102, second)

        queue.Remove(101)
        queue.Remove(101)

        self.assertIsNone(queue.Get(101))
        self.assertIs(queue.Get(102), second)
        queue.Remove(102)
