import errno
import os
import unittest
from unittest.mock import patch

from unitree_sdk2py.utils import thread
from unitree_sdk2py.utils.future import FutureResult


class RecurrentTimerTest(unittest.TestCase):
    def test_timer_is_closed_on_worker_failure(self):
        for failure in ("setup", "read"):
            with self.subTest(failure=failure):
                fd = os.open(os.devnull, os.O_RDONLY)
                try:
                    with patch.object(thread, "timerfd_create", return_value=fd), \
                            patch.object(thread, "timerfd_settime") as arm, \
                            patch.object(thread, "os", wraps=os) as worker_os:
                        failing_call = arm if failure == "setup" else worker_os.read
                        failing_call.side_effect = OSError(errno.EIO, "timer failure")
                        worker = thread.RecurrentThread(0.1, target=lambda: None)
                        worker.Start()
                        result = worker.GetResult(timeout=2)
                        self.assertEqual(result.code, FutureResult.FUTURE_ERR_FAILED)
                        self.assertIn("timer failure", result.msg)
                        worker_os.close.assert_called_once_with(fd)
                finally:
                    try:
                        os.fstat(fd)
                    except OSError:
                        pass
                    else:
                        os.close(fd)
