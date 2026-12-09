import os
import socket
import time
from contextlib import suppress
from pathlib import Path
from shutil import which
from subprocess import PIPE, Popen, TimeoutExpired
from uuid import uuid4

import pytest
import requests

from ru.hse.client.Client import Client


def _wait_port(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.monotonic() + timeout_s
    url = f"http://{host}:{port}"

    with requests.Session() as session:
        session.trust_env = False

        while time.monotonic() < deadline:
            try:
                response = session.get(url, timeout=0.5)
                if response.status_code == 200:
                    return
            except requests.RequestException:
                pass

            time.sleep(0.1)

    raise RuntimeError(f"Server not ready: {url}")


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


class TestServerClientSystem:
    server_url = ""

    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            type(self).server_url = server_url
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        port = _find_free_port()
        type(self).server_url = f"http://127.0.0.1:{port}"
        java_executable = which("java")
        if java_executable is None:
            pytest.skip("Java runtime is required for system tests")
        process = Popen(
            [java_executable, "-jar", jar_path.name, str(port)],
            cwd=str(server_dir),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            text=True,
        )

        _wait_port("127.0.0.1", port, timeout_s=12)

        yield "local-server"

        with suppress(BrokenPipeError, OSError):
            if process.stdin:
                process.stdin.write("stop\n")
                process.stdin.flush()

        try:
            process.wait(timeout=5)
        except TimeoutExpired:
            process.terminate()
            try:
                process.wait(timeout=3)
            except TimeoutExpired:
                process.kill()
                with suppress(TimeoutExpired):
                    process.wait(timeout=3)

    def setup_method(self):
        self.client = Client(self.server_url, None)

    def test_client_register_success(self):
        # arrange
        login = f"loginRegister_{uuid4().hex[:12]}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        login = f"loginRelogin_{uuid4().hex[:12]}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
