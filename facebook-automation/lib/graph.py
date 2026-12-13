"""Small Facebook Graph API client (standard library only)."""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request


class GraphError(RuntimeError):
    pass


class Graph:
    def __init__(self, page_id: str, token: str, version: str = "v23.0", timeout: int = 30):
        self.page_id = page_id
        self.token = token
        self.base = f"https://graph.facebook.com/{version}"
        self.timeout = timeout

    def _call(self, method: str, path: str, params: dict | None = None) -> dict:
        params = dict(params or {})
        params["access_token"] = self.token
        url = f"{self.base}/{path.lstrip('/')}"
        data = None
        if method == "GET":
            url += "?" + urllib.parse.urlencode(params)
        else:
            data = urllib.parse.urlencode(params).encode()
        req = urllib.request.Request(url, data=data, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode(errors="replace")
            try:
                err = json.loads(body).get("error", {})
                msg = f"{err.get('type', 'Error')} ({err.get('code')}): {err.get('message')}"
            except ValueError:
                msg = body[:300]
            # Never echo the token back into logs.
            raise GraphError(msg.replace(self.token, "***")) from None

    # ---- posts -------------------------------------------------------
    def publish(self, message: str, image_url: str | None = None,
                link: str | None = None) -> str:
        if image_url:
            res = self._call("POST", f"{self.page_id}/photos",
                             {"url": image_url, "caption": message})
            return res.get("post_id") or res.get("id", "")
        params = {"message": message}
        if link:
            params["link"] = link
        return self._call("POST", f"{self.page_id}/feed", params).get("id", "")

    def recent_posts(self, limit: int = 10) -> list[dict]:
        res = self._call("GET", f"{self.page_id}/posts",
                         {"fields": "id,created_time,message", "limit": limit})
        return res.get("data", [])

    # ---- comments ----------------------------------------------------
    def comments(self, post_id: str, limit: int = 50) -> list[dict]:
        res = self._call("GET", f"{post_id}/comments", {
            "fields": "id,message,created_time,from,comment_count",
            "filter": "toplevel", "order": "reverse_chronological", "limit": limit,
        })
        return res.get("data", [])

    def replies(self, comment_id: str, limit: int = 25) -> list[dict]:
        res = self._call("GET", f"{comment_id}/comments",
                         {"fields": "id,from", "limit": limit})
        return res.get("data", [])

    def reply(self, comment_id: str, message: str) -> str:
        return self._call("POST", f"{comment_id}/comments", {"message": message}).get("id", "")
