#!/usr/bin/env python3
"""Shared QuantConnect API transport for the global research skill."""

import argparse
import base64
import getpass
import hashlib
import http.client
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request
from uuid import uuid4

WORKSPACE = Path(os.environ.get("QC_WORKSPACE", os.getcwd())).resolve()
CREDENTIALS = WORKSPACE / ".qc-credentials.json"
DEFAULT_ORGANIZATION = "e3a15592dbe2edf951f72e5646f79de2"
READ_ENDPOINTS = {
    "authenticate", "projects/read", "projects/collaboration/read", "files/read",
    "compile/read", "backtests/read", "backtests/list", "backtests/read/log",
    "backtests/chart/read", "object/properties",
}
WRITE_ENDPOINTS = {
    "projects/create", "files/create", "files/update", "compile/create",
    "backtests/create", "object/set",
}


class TransientAPIError(SystemExit):
    pass


def load_credentials():
    """Load credentials without exposing them in output or tracebacks.

    Codex Cloud supplies the raw values through environment variables. Local
    sessions continue to use the workspace credential file created by setup.
    """
    environment_user_id = os.environ.get("QC_USER_ID", "").strip()
    environment_token = os.environ.get("QC_API_TOKEN", "").strip()
    if bool(environment_user_id) != bool(environment_token):
        raise SystemExit(
            "Set both QC_USER_ID and QC_API_TOKEN, or unset both and use "
            f"{CREDENTIALS}."
        )
    if environment_user_id:
        if not environment_user_id.isdigit():
            raise SystemExit("QC_USER_ID must be numeric.")
        return {
            "user_id": environment_user_id,
            "api_token": environment_token,
        }, "environment variables"
    if not CREDENTIALS.exists():
        raise SystemExit(
            "QuantConnect credentials were not found. In Codex Cloud, configure "
            "QC_USER_ID and QC_API_TOKEN as environment variables. Locally, run "
            "qc_common.py setup from the intended workspace root."
        )
    try:
        credentials = json.loads(CREDENTIALS.read_text())
    except (OSError, json.JSONDecodeError):
        raise SystemExit(f"Could not read valid JSON from {CREDENTIALS}.") from None
    user_id = str(credentials.get("user_id", "")).strip()
    token = str(credentials.get("api_token", "")).strip()
    if not user_id.isdigit() or not token:
        raise SystemExit(
            f"{CREDENTIALS} must contain a numeric user_id and nonempty api_token."
        )
    return {"user_id": user_id, "api_token": token}, str(CREDENTIALS)


def sanitize(value):
    if isinstance(value, dict):
        return {
            key: (
                "[REDACTED]"
                if any(term in key.lower() for term in
                       ("token", "secret", "password", "encryptionkey"))
                else sanitize(item)
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [sanitize(item) for item in value]
    return value


def setup():
    if not sys.stdin.isatty():
        raise SystemExit("Run setup in an interactive terminal.")
    user_id = input("QuantConnect user ID: ").strip()
    token = getpass.getpass("QuantConnect API token (hidden): ").strip()
    if not user_id.isdigit() or not token:
        raise SystemExit("A numeric user ID and nonempty API token are required.")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW
    fd = os.open(CREDENTIALS, flags, 0o600)
    with os.fdopen(fd, "w") as stream:
        os.fchmod(stream.fileno(), 0o600)
        json.dump({"user_id": user_id, "api_token": token}, stream)
    print(f"Credentials saved securely in {CREDENTIALS}")


def api_read(endpoint, payload=None):
    if endpoint not in READ_ENDPOINTS:
        raise ValueError("Unsupported read endpoint")
    for attempt in range(3):
        try:
            return api_request(endpoint, payload)
        except TransientAPIError:
            if attempt == 2:
                raise
            print(f"Temporary QuantConnect error reading {endpoint}; retrying.",
                  file=sys.stderr)
            time.sleep(2 ** (attempt + 1))


def object_store_upload(path, key, organization_id=DEFAULT_ORGANIZATION):
    return api_request(
        "object/set", {"organizationId": organization_id, "key": key},
        object_data=path.read_bytes(),
    )


def api_request(endpoint, payload=None, *, object_data=None):
    if endpoint not in READ_ENDPOINTS | WRITE_ENDPOINTS:
        raise ValueError("Unsupported research endpoint")
    if (endpoint == "object/set") != (object_data is not None):
        raise ValueError("Object Store uploads require a file")
    credentials, _ = load_credentials()
    timestamp = str(int(time.time()))
    digest = hashlib.sha256(
        f"{credentials['api_token']}:{timestamp}".encode()
    ).hexdigest()
    auth = base64.b64encode(
        f"{credentials['user_id']}:{digest}".encode()
    ).decode()
    content_type = "application/json"
    if object_data is None:
        body = json.dumps(payload or {}).encode()
    else:
        boundary = uuid4().hex
        content_type = f"multipart/form-data; boundary={boundary}"
        fields = [
            (
                f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"'
                f"\r\n\r\n{value}\r\n"
            ).encode()
            for key, value in payload.items()
        ]
        fields.append(
            (
                f'--{boundary}\r\nContent-Disposition: form-data; '
                'name="objectData"; filename="upload"\r\n'
                "Content-Type: application/octet-stream\r\n\r\n"
            ).encode()
        )
        body = b"".join(fields) + object_data + f"\r\n--{boundary}--\r\n".encode()
    request = urllib.request.Request(
        "https://www.quantconnect.com/api/v2/" + endpoint,
        data=body,
        headers={
            "Authorization": f"Basic {auth}",
            "Timestamp": timestamp,
            "Content-Type": content_type,
        },
        method="POST",
    )

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    try:
        with urllib.request.build_opener(NoRedirect).open(
            request, timeout=30
        ) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        error_type = (
            TransientAPIError
            if exc.code in {429, 500, 502, 503, 504}
            else SystemExit
        )
        raise error_type(
            f"QuantConnect API failed with HTTP {exc.code}; credentials omitted."
        ) from None
    except (
        urllib.error.URLError, TimeoutError, ConnectionError,
        http.client.IncompleteRead,
    ):
        raise TransientAPIError(
            "Connection failed or timed out; inspect state before retrying a mutation."
        ) from None
    if result.get("success") is not True:
        errors = json.dumps(sanitize(result.get("errors", ["Unspecified API error"])))
        errors = errors.replace(credentials["api_token"], "[REDACTED]")
        raise SystemExit("QuantConnect API request failed: " + errors)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("setup", "check"))
    args = parser.parse_args()
    if args.command == "setup":
        setup()
    else:
        api_read("authenticate")
        _, source = load_credentials()
        print(f"QuantConnect API authentication succeeded using {source}.")


if __name__ == "__main__":
    main()
