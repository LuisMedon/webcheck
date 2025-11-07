import socket
import ssl
from urllib.parse import urlparse
from datetime import datetime
from typing import Dict, Any

class SSLChecker:

    def __init__(self, url: str, timeout: float = 10.0):
        self.url = url
        self.timeout = timeout

    def _get_hostname_port(self):
        
        parsed = urlparse(self.url)
        hostname = parsed.hostname
        port = parsed.port or 443
        return hostname, port

    async def check(self) -> Dict[str, Any]:

        hostname, port = self._get_hostname_port()
        if not hostname:
            return {"error": "invalid_url", "message": "Cannot extract hostname."}

        context = ssl.create_default_context()

        try:
            with socket.create_connection((hostname, port), timeout=self.timeout) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()

                    not_after = cert.get("notAfter")
                    not_before = cert.get("notBefore")

                    def parse_date(value: str):
                        return datetime.strptime(value, "%b %d %H:%M:%S %Y %Z")

                    expires_at = parse_date(not_after) if not_after else None
                    valid_from = parse_date(not_before) if not_before else None
                    days_left = (expires_at - datetime.utcnow()).days if expires_at else None

                    return {
                        "issuer": dict(x[0] for x in cert.get("issuer", [])),
                        "subject": dict(x[0] for x in cert.get("subject", [])),
                        "valid_from": valid_from.isoformat() if valid_from else None,
                        "expires_at": expires_at.isoformat() if expires_at else None,
                        "days_left": days_left,
                    }

        except ssl.SSLError as e:
            return {"error": "ssl_error", "message": str(e)}

        except socket.timeout:
            return {"error": "timeout", "message": f"Connection to {hostname} timed out."}

        except Exception as e:
            return {"error": "connection_error", "message": str(e)}
