from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit


class SafetyError(ValueError):
    """Raised when a target URL violates the outbound-request safety policy."""


def validate_target(url: str, *, allow_private: bool = False) -> str:
    value = url.strip()
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except ValueError as exc:
        raise SafetyError(f"Invalid target URL: {exc}") from exc

    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise SafetyError("Target must be an absolute http:// or https:// URL")
    if parsed.username or parsed.password:
        raise SafetyError("Credentials in target URLs are not allowed")
    if parsed.fragment:
        raise SafetyError("URL fragments are not allowed")
    if port is not None and not 1 <= port <= 65535:
        raise SafetyError("Target port must be between 1 and 65535")
    if parsed.scheme == "http" and not allow_private:
        raise SafetyError("Plain HTTP requires --allow-private; use HTTPS for remote targets")

    host = parsed.hostname.rstrip(".").lower()
    if not allow_private:
        try:
            addresses = {ipaddress.ip_address(host)}
        except ValueError:
            try:
                records = socket.getaddrinfo(host, port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
            except socket.gaierror as exc:
                raise SafetyError(f"Target hostname could not be resolved: {host}") from exc
            addresses = {ipaddress.ip_address(record[4][0].split("%", 1)[0]) for record in records}
        if not addresses:
            raise SafetyError("Target hostname resolved to no addresses")
        blocked = [address for address in addresses if not address.is_global]
        if blocked:
            raise SafetyError("Target resolves to a non-public IP address; use an isolated local test with --allow-private")

    return value
