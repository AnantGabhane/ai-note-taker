import re
from dataclasses import dataclass
from enum import Enum
from urllib.parse import urlparse


class LinkCategory(Enum):
    GITHUB = "GitHub"
    YOUTUBE = "YouTube"
    TWITTER = "Twitter"
    DOCUMENTATION = "Documentation"
    UNKNOWN = "Unknown"


@dataclass
class Link:
    url: str
    category: LinkCategory = LinkCategory.UNKNOWN


URL_PATTERN = re.compile(r'https?://[^\s<>\"\')\]]+')

CATEGORY_RULES: list[tuple[list[str], LinkCategory]] = [
    (["github.com", "gist.github.com"], LinkCategory.GITHUB),
    (["youtube.com", "youtu.be", "www.youtube.com"], LinkCategory.YOUTUBE),
    (["twitter.com", "x.com", "www.twitter.com"], LinkCategory.TWITTER),
    (["docs.python.org", "docs.microsoft.com", "developer.mozilla.org", "docs.rs"], LinkCategory.DOCUMENTATION),
]


def extract_links(text: str) -> list[Link]:
    urls = URL_PATTERN.findall(text)
    return [Link(url=url.rstrip(".,;:!?")) for url in urls]


def classify_link(url: str) -> LinkCategory:
    hostname = urlparse(url).hostname or ""
    for domains, category in CATEGORY_RULES:
        if hostname in domains:
            return category
    return LinkCategory.UNKNOWN
