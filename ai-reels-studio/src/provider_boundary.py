"""Execution boundary for project-managed ElevenLabs requests."""
from urllib.error import HTTPError, URLError
import re
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


urlopen = build_opener(NoRedirect()).open


def deny_synthesis():
    raise PermissionError("Synthesis denied: independent owner authorization is unavailable.")


def open_provider(request, *, timeout):
    if request.get_method() != "GET" or request.data is not None:
        deny_synthesis()
    if not re.fullmatch(
        r"https://api[.]elevenlabs[.]io/v1/(?:models|user/subscription|voices(?:/[A-Za-z0-9]+)?)",
        request.full_url,
    ):
        raise PermissionError("ElevenLabs metadata endpoint is outside the allowlist.")
    if not request.get_header("Xi-api-key"):
        raise RuntimeError("ElevenLabs credential is missing.")
    try:
        return urlopen(request, timeout=timeout)
    except HTTPError as error:
        raise RuntimeError(f"ElevenLabs returned HTTP {error.code}.") from None
    except (URLError, OSError):
        raise RuntimeError("ElevenLabs connection failed.") from None
