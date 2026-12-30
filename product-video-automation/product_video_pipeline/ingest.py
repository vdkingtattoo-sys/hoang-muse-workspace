from html.parser import HTMLParser
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "nav"}:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "nav"} and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            text = " ".join(data.split())
            if text:
                self.parts.append(text)


def fetch_text(url: str, timeout: int = 12) -> dict:
    if not url:
        return {"url": "", "title": "", "text": ""}
    request = Request(url, headers={"User-Agent": "ProductVideoPipeline/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type and "text/plain" not in content_type:
                return {"url": url, "title": "", "text": ""}
            raw = response.read(2_000_000).decode("utf-8", errors="replace")
    except Exception as exc:
        return {"url": url, "title": "", "text": "", "error": str(exc)}

    parser = TextExtractor()
    parser.feed(raw)
    title = ""
    lower = raw.lower()
    if "<title" in lower:
        start = lower.find("<title")
        end_tag = lower.find(">", start)
        end = lower.find("</title>", end_tag)
        if end_tag >= 0 and end >= 0:
            title = raw[end_tag + 1:end].strip()

    text = " ".join(parser.parts)
    return {
        "url": url,
        "domain": urlparse(url).netloc,
        "title": title,
        "text": text[:20_000],
    }
