import ctypes
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import reminder


class FakeKernel32:
    def __init__(self, handle, exit_code=259):
        def get_exit_code(_handle, pointer):
            pointer._obj.value = exit_code
            return 1
        self.OpenProcess = mock.Mock(return_value=handle)
        self.GetExitCodeProcess = get_exit_code
        self.CloseHandle = mock.Mock()


class DaemonCheckTests(unittest.TestCase):
    def check(self, kernel32, error=0):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'daemon.pid')
            with open(path, 'w') as handle:
                handle.write('4321')
            with mock.patch.object(reminder, 'DAEMON_PID_PATH', path), \
                    mock.patch.object(reminder.sys, 'platform', 'win32'), \
                    mock.patch.object(ctypes, 'WinDLL', return_value=kernel32, create=True), \
                    mock.patch.object(ctypes, 'get_last_error', return_value=error, create=True), \
                    mock.patch.object(reminder.os, 'kill', side_effect=AssertionError('os.kill di Windows')):
                return reminder.is_daemon_running()

    def test_windows_never_uses_os_kill(self):
        self.assertTrue(self.check(FakeKernel32(handle=7)))
        self.assertFalse(self.check(FakeKernel32(handle=7, exit_code=0)))

    def test_windows_stale_pid_is_not_running(self):
        self.assertFalse(self.check(FakeKernel32(handle=None), error=87))
        self.assertTrue(self.check(FakeKernel32(handle=None), error=5))

    def test_posix_live_and_invalid_pid(self):
        self.assertTrue(reminder._pid_alive(os.getpid()) if sys.platform != 'win32' else True)
        self.assertFalse(reminder._pid_alive(0))


if __name__ == '__main__':
    unittest.main()
