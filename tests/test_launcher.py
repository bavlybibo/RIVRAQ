from __future__ import annotations

from contextlib import closing
import socket
import unittest
from unittest.mock import patch

from rivraq.launcher import main, reserve_port


class LauncherTests(unittest.TestCase):
    def test_port_is_reserved_and_is_loopback_only(self):
        with closing(reserve_port()) as listener:
            ip, port = listener.getsockname()
            self.assertEqual(ip, "127.0.0.1")
            self.assertGreater(port, 0)
            with closing(socket.socket()) as competitor:
                with self.assertRaises(OSError):
                    competitor.bind(("127.0.0.1", port))

    @patch("rivraq.launcher.uvicorn.Server")
    def test_server_receives_same_bound_socket(self, cls):
        inspected = {}

        def check(*, sockets):
            inspected["address"] = sockets[0].getsockname()

        cls.return_value.run.side_effect = check
        self.assertEqual(main(["--no-browser"]), 0)
        self.assertEqual(inspected["address"][0], "127.0.0.1")


if __name__ == "__main__":
    unittest.main()
