from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit, urlunsplit


class SafetyError(ValueError):
    """Raised when a target URL violates the outbound-request safety policy."""


def redact_target(url: str) -> str:
    """Remove query-string values before a target URL is written to a report."""
    parsed = urlsplit(url)
    return urlunsplit(
        (parsed.scheme, parsed.netloc, parsed.path, "REDACTED" if parsed.query else "", "")
    )


def validate_target(
    url: str,
    *,
    allowed_hosts: set[str] | None = None,
    allow_private: bool = False,
) -> str:
    value = url.strip()
    if not value:
        raise SafetyError("Target URL cannot be empty")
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

    host = parsed.hostname.rstrip(".").lower()
    if parsed.scheme == "http" and not allow_private:
        raise SafetyError("Plain HTTP is allowed only with --allow-private for isolated testing")

    hosts = {item.strip().rstrip(".").lower() for item in (allowed_hosts or set()) if item.strip()}
    if not allow_private and host not in hosts:
        raise SafetyError(f"Target host {host!r} is not in --allowed-host; use an exact hostname")

    try:
        addresses = {ipaddress.ip_address(host)}
    except ValueError:
        try:
            records = socket.getaddrinfo(
                host,
                port or (443 if parsed.scheme == "https" else 80),
                type=socket.SOCK_STREAM,
            )
        except socket.gaierror as exc:
            raise SafetyError(f"Target hostname could not be resolved: {host}") from exc
        addresses = {
            ipaddress.ip_address(record[4][0].split("%", 1)[0])
            for record in records
        }

    if not addresses:
        raise SafetyError("Target hostname resolved to no addresses")

    for address in addresses:
        if allow_private:
            if address.is_private or address.is_loopback:
                continue
            raise SafetyError("--allow-private is restricted to private/loopback addresses")
        if not address.is_global:
            raise SafetyError(
                "Target resolves to a non-public IP address; private/loopback targets "
                "require --allow-private and an isolated test environment"
            )

    return value
