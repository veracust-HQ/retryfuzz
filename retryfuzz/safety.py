from urllib.parse import urlsplit

class SafetyError(ValueError): pass

def validate_target(url: str, *, allow_private: bool = False) -> str:
    p = urlsplit(url.strip())
    if p.scheme not in {"http", "https"} or not p.hostname: raise SafetyError("Target must be an absolute http:// or https:// URL")
    if p.username or p.password: raise SafetyError("Credentials in target URLs are not allowed")
    host = p.hostname.lower()
    if not allow_private and host in {"localhost", "127.0.0.1", "::1", "0.0.0.0"}:
        raise SafetyError("Loopback targets require --allow-private (intended for local demos)")
    if p.scheme == "http" and not allow_private:
        raise SafetyError("Plain HTTP is only allowed with --allow-private; use HTTPS for remote targets")
    return url.strip()
