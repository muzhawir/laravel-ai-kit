import contextlib
import io
import sys
import unittest
from unittest import mock

import ftk


class EntryPointTest(unittest.TestCase):
    def test_python_older_than_3_15_is_refused(self) -> None:
        err = io.StringIO()
        with (
            mock.patch.object(sys, "version_info", (3, 14, 9)),
            mock.patch.object(sys, "argv", ["ftk.py", "--help"]),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(err),
        ):
            try:
                status = ftk.main()
            except SystemExit:
                self.fail("Python 3.14 reached the command line")
        self.assertEqual(status, 2)
        self.assertIn("Python 3.15 or newer is required", err.getvalue())

    def test_python_3_15_reaches_the_command_line(self) -> None:
        out = io.StringIO()
        with (
            mock.patch.object(sys, "version_info", (3, 15, 0)),
            mock.patch.object(sys, "argv", ["ftk.py", "--help"]),
            contextlib.redirect_stdout(out),
            self.assertRaises(SystemExit) as exit_,
        ):
            ftk.main()
        self.assertEqual(exit_.exception.code, 0)
        self.assertIn("usage: ftk.py", out.getvalue())
