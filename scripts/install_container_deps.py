"""Build-only wheel installation; the optional proxy CA never enters the image."""

import os
import sys
from pathlib import Path


if __name__ == "__main__":
    requirements, target = sys.argv[1:]
    secret = Path("/run/secrets/proxy_ca")
    env = os.environ.copy()
    if secret.is_file():
        env["SSL_CERT_FILE"] = str(secret)
    os.execve(
        "/usr/local/bin/uv",
        [
            "uv",
            "pip",
            "install",
            "--system-certs",
            "--python",
            sys.executable,
            "--target",
            target,
            "--only-binary",
            ":all:",
            "--no-deps",
            "--require-hashes",
            "-r",
            requirements,
        ],
        env,
    )
