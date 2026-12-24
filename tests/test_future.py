import unittest
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
from threading import Condition
from unittest.mock import patch

from unitree_sdk2py.utils import future


class FutureTest(unittest.TestCase):
    def test_completion_wakes_every_waiter(self):
        for success in (True, False):
            with self.subTest(success=success):
                waiting = Queue()

                class ObservedCondition(Condition):
                    def wait(self, timeout=None):
                        waiting.put(True)
                        return super().wait(timeout)

                with patch.object(future, "Condition", ObservedCondition):
                    result = future.Future()

                with ThreadPoolExecutor(max_workers=3) as pool:
                    ready = pool.submit(result.Wait, 2)
                    readers = [pool.submit(result.GetResult, 2) for _ in range(2)]
                    for _ in range(3):
                        waiting.get(timeout=2)

                    if success:
                        result.Ready("done")
                    else:
                        result.Fail("failed")

                    self.assertTrue(ready.result())
                    for reader in readers:
                        response = reader.result()
                        if success:
                            self.assertEqual(response.code, future.FutureResult.FUTURE_SUCC)
                            self.assertEqual(response.value, "done")
                        else:
                            self.assertEqual(response.code, future.FutureResult.FUTURE_ERR_FAILED)
                            self.assertEqual(response.msg, "failed")
