import ipaddress
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class _SearchResultParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results = []
        self._current = None
        self._capture = None

    @staticmethod
    def _has_class(attrs, wanted):
        classes = dict(attrs).get("class", "")
        return wanted in classes.split()

    def handle_starttag(self, tag, attrs):
        if tag == "a" and self._has_class(attrs, "result__a"):
            href = dict(attrs).get("href", "")
            self._current = {"url": href, "title": ""}
            self._capture = "title"

        elif tag in ("a", "div", "span") and self._has_class(
            attrs, "result__snippet"
        ):
            if self.results:
                self._current = self.results[-1]
            else:
                self._current = {"url": "", "title": "", "snippet": ""}
                self.results.append(self._current)

            self._capture = "snippet"
            self._current["snippet"] = ""

    def handle_data(self, data):
        if self._current is None or self._capture is None:
            return

        key = self._capture
        self._current[key] = (
            self._current.get(key, "") + data
        )

    def handle_endtag(self, tag):
        if tag == "a" and self._capture == "title":
            if self._current:
                self.results.append(self._current)
            self._current = None
            self._capture = None

        elif tag in ("a", "div", "span") and self._capture == "snippet":
            self._capture = None


class NexusV66DuckDuckGoProvider:
    VERSION = "6.6.0"
    ENDPOINT = "https://html.duckduckgo.com/html/"

    def __init__(self, timeout=12, max_results=8, opener=None):
        self.timeout = max(3, min(int(timeout), 20))
        self.max_results = max(1, min(int(max_results), 20))
        self.opener = opener or urllib.request.build_opener(
            _NoRedirectHandler()
        )

    def health(self):
        return {
            "status": "READY",
            "provider": "duckduckgo_html",
            "endpoint": self.ENDPOINT,
            "network_access": "EXPLICIT_OPT_IN_ONLY",
            "automatic_memory_write": False,
            "execution_allowed": False,
        }

    @staticmethod
    def _safe_result_url(raw_url):
        if not isinstance(raw_url, str) or len(raw_url) > 2048:
            return None

        raw_url = raw_url.strip()
        parsed = urllib.parse.urlparse(raw_url)

        # Unwrap DuckDuckGo redirect links without visiting them.
        if parsed.hostname in ("duckduckgo.com", "www.duckduckgo.com"):
            values = urllib.parse.parse_qs(parsed.query)
            target = values.get("uddg", [])
            if target:
                raw_url = target[0]
                parsed = urllib.parse.urlparse(raw_url)

        if parsed.scheme.lower() != "https":
            return None

        if not parsed.hostname or parsed.username or parsed.password:
            return None

        if parsed.port not in (None, 443):
            return None

        host = parsed.hostname.lower().rstrip(".")

        if host == "localhost" or host.endswith(".localhost"):
            return None

        if host.endswith(".local") or host.endswith(".internal"):
            return None

        try:
            address = ipaddress.ip_address(host)
            if not address.is_global:
                return None
        except ValueError:
            if not re.fullmatch(
                r"(?=.{1,253}$)[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?",
                host,
            ):
                return None

        return urllib.parse.urlunparse(parsed)

    def search(self, query):
        if not isinstance(query, str) or not query.strip():
            return {"status": "INVALID_QUERY", "results": []}

        query = query.strip()

        if len(query) > 2000:
            return {"status": "QUERY_TOO_LARGE", "results": []}

        encoded = urllib.parse.urlencode({"q": query})
        request = urllib.request.Request(
            self.ENDPOINT + "?" + encoded,
            headers={
                "User-Agent": "NEXUS-X-Research/6.6",
                "Accept": "text/html",
            },
            method="GET",
        )

        try:
            response = self.opener.open(
                request,
                timeout=self.timeout,
            )
            try:
                body = response.read(1024 * 1024 + 1)
            finally:
                close = getattr(response, "close", None)
                if callable(close):
                    close()

            if len(body) > 1024 * 1024:
                return {
                    "status": "RESPONSE_TOO_LARGE",
                    "results": [],
                }

            html = body.decode("utf-8", errors="replace")

            challenge_markers = (
                "anomaly-modal",
                "challenge-form",
                "anomaly.js",
                "unfortunately, bots use duckduckgo too",
            )
            lowered_html = html.lower()

            if any(marker in lowered_html for marker in challenge_markers):
                return {
                    "status": "PROVIDER_BLOCKED",
                    "provider": "duckduckgo_html",
                    "reason": "AUTOMATED_REQUEST_CHALLENGE",
                    "count": 0,
                    "results": [],
                    "research_performed": False,
                    "source_pages_fetched": False,
                    "automatic_memory_write": False,
                    "execution_allowed": False,
                }

            parser = _SearchResultParser()
            parser.feed(html)

            safe_results = []
            seen = set()

            for item in parser.results:
                url = self._safe_result_url(item.get("url", ""))

                if not url or url in seen:
                    continue

                title = " ".join(
                    item.get("title", "").split()
                )[:300]
                snippet = " ".join(
                    item.get("snippet", "").split()
                )[:1500]

                if not title:
                    continue

                seen.add(url)
                safe_results.append({
                    "title": title,
                    "url": url,
                    "snippet": snippet,
                    "source_provider": "duckduckgo_html",
                    "content_fetched": False,
                })

                if len(safe_results) >= self.max_results:
                    break

            if not safe_results:
                return {
                    "status": "NO_RESULTS",
                    "provider": "duckduckgo_html",
                    "query": query,
                    "count": 0,
                    "results": [],
                    "research_performed": False,
                    "source_pages_fetched": False,
                    "automatic_memory_write": False,
                    "execution_allowed": False,
                }

            return {
                "status": "RESULTS_RECEIVED",
                "provider": "duckduckgo_html",
                "query": query,
                "count": len(safe_results),
                "results": safe_results,
                "research_performed": True,
                "source_pages_fetched": False,
                "automatic_memory_write": False,
                "execution_allowed": False,
            }

        except urllib.error.HTTPError as exc:
            return {
                "status": "PROVIDER_HTTP_ERROR",
                "reason": str(exc.code),
                "results": [],
                "research_performed": False,
            }
        except (urllib.error.URLError, TimeoutError, socket.timeout):
            return {
                "status": "PROVIDER_CONNECTION_ERROR",
                "results": [],
                "research_performed": False,
            }
        except Exception as exc:
            return {
                "status": "PROVIDER_ERROR",
                "reason": type(exc).__name__,
                "results": [],
                "research_performed": False,
            }


class NexusV66ResearchIntegration:
    VERSION = "6.6.0"

    def __init__(self, hub, provider=None):
        registry = getattr(
            getattr(hub, "advanced", None),
            "research",
            None,
        )

        if registry is None or not callable(
            getattr(registry, "register", None)
        ):
            raise ValueError("V6.5_RESEARCH_REGISTRY_NOT_AVAILABLE")

        self.hub = hub
        self.provider = provider or NexusV66DuckDuckGoProvider()
        self.registry = registry

        registration = self.registry.register(
            "duckduckgo_html",
            self.provider,
        )

        if not isinstance(registration, dict):
            raise ValueError("INVALID_REGISTRATION_RESPONSE")

        if registration.get("status") != "REGISTERED":
            raise ValueError("RESEARCH_PROVIDER_REGISTRATION_FAILED")

        self.registration = registration

    def health(self):
        return {
            "status": "CONNECTED",
            "version": self.VERSION,
            "provider": self.provider.health(),
            "registration": self.registration,
            "automatic_memory_write": False,
            "execution_allowed": False,
        }

    def search(self, query, allow_live=False):
        if allow_live is not True:
            return {
                "status": "LIVE_RESEARCH_DISABLED",
                "research_performed": False,
                "execution_allowed": False,
            }

        return self.hub.research_search(
            provider_name="duckduckgo_html",
            query=query,
            allow_live=True,
        )
