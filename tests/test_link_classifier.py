from teams_to_obsidian.link_classifier import extract_links, classify_link, LinkCategory


class TestExtractLinks:
    def test_extracts_single_url(self):
        text = "Check out https://github.com/user/repo for the code"
        links = extract_links(text)
        assert len(links) == 1
        assert links[0].url == "https://github.com/user/repo"

    def test_extracts_multiple_urls(self):
        text = "See https://github.com/user/repo and https://youtube.com/watch?v=123"
        links = extract_links(text)
        assert len(links) == 2

    def test_no_urls_returns_empty(self):
        text = "No links here, just plain text"
        links = extract_links(text)
        assert links == []

    def test_handles_http_and_https(self):
        text = "http://example.com and https://example.org"
        links = extract_links(text)
        assert len(links) == 2

    def test_extracts_url_with_path_and_query(self):
        text = "Visit https://github.com/user/repo/blob/main/README.md?plain=1#L10"
        links = extract_links(text)
        assert len(links) == 1
        assert "github.com" in links[0].url


class TestClassifyLink:
    def test_github_url(self):
        assert classify_link("https://github.com/user/repo") == LinkCategory.GITHUB

    def test_youtube_url(self):
        assert classify_link("https://youtube.com/watch?v=123") == LinkCategory.YOUTUBE
        assert classify_link("https://youtu.be/123") == LinkCategory.YOUTUBE

    def test_twitter_url(self):
        assert classify_link("https://twitter.com/user/status/123") == LinkCategory.TWITTER
        assert classify_link("https://x.com/user/status/123") == LinkCategory.TWITTER

    def test_documentation_url(self):
        assert classify_link("https://docs.python.org/3/library/re.html") == LinkCategory.DOCUMENTATION

    def test_unknown_url(self):
        assert classify_link("https://random-blog.example.com/post") == LinkCategory.UNKNOWN
