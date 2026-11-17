import unittest

from crawl import (
    extract_page_data,
    get_first_paragraph_from_html,
    get_heading_from_html,
    get_images_from_html,
    get_urls_from_html,
    normalize_url,
)


class TestCrawl(unittest.TestCase):
    """
    Normalize url test cases
    """

    def test_normalize_url_https_non_trailing(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_https_trailing(self):
        input_url = "https://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_http_non_trailing(self):
        input_url = "http://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_http_trailing(self):
        input_url = "http://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    """
    Get headings tests
    """

    def test_get_heading_from_html_basic(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_header_fallback(self):
        input_body = "<html><body><h2>Test Title</h2></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_no_header(self):
        input_body = "<html><body>Testing</body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    """
    First paragraph test
    """

    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_basic(self):
        input_body = """<html><body>
                <p>Main paragraph.</p>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_no_paragraph(self):
        input_body = """<html><body>
            Main paragraph.
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    """
    Get_urls_testing
    """

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/apes/bananas"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/apes/bananas"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_get_multiple_tags(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a><a href="https://crawl-test.com"></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com", "https://crawl-test.com"]
        self.assertEqual(actual, expected)

    """
    Get_images_from_html Testing
    """

    def test_get_images_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_multiple_links(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body><img src="/pogo.png" alt="Logo"></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/logo.png",
            "https://crawler-test.com/pogo.png",
        ]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_No_links(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img  alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    """
    Extract page data testing
    """

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty_html(self):
        actual = extract_page_data("", "https://example.com")

        expected = {
            "url": "https://example.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_elements(self):
        html = """
        <html><body>
            <h1>First Heading</h1>
            <h1>Second Heading</h1>
            <p>First paragraph.</p>
            <p>Second paragraph.</p>
            <a href="/one">One</a>
            <a href="/two">Two</a>
            <img src="/first.png">
            <img src="/second.png">
        </body></html>
        """

        actual = extract_page_data(html, "https://example.com")

        expected = {
            "url": "https://example.com",
            "heading": "First Heading",
            "first_paragraph": "First paragraph.",
            "outgoing_links": [
                "https://example.com/one",
                "https://example.com/two",
            ],
            "image_urls": [
                "https://example.com/first.png",
                "https://example.com/second.png",
            ],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_absolute_and_relative_urls(self):
        html = """
        <h1>URLs</h1>
        <a href="/absolute-path">Root relative</a>
        <a href="relative-path">Relative</a>
        <a href="https://other.com/page">External</a>
        <img src="../images/photo.png">
        """

        actual = extract_page_data(html, "https://example.com/articles/post/")

        self.assertEqual(
            actual["outgoing_links"],
            [
                "https://example.com/absolute-path",
                "https://example.com/articles/post/relative-path",
                "https://other.com/page",
            ],
        )
        self.assertEqual(
            actual["image_urls"],
            ["https://example.com/articles/images/photo.png"],
        )

    def test_extract_page_data_missing_attributes(self):
        html = """
        <h1>Missing Attributes</h1>
        <a>Link without href</a>
        <a href="/valid">Valid link</a>
        <img alt="Missing src">
        <img src="/valid.png">
        """

        actual = extract_page_data(html, "https://example.com")

        self.assertEqual(
            actual["outgoing_links"],
            ["https://example.com/valid"],
        )
        self.assertEqual(
            actual["image_urls"],
            ["https://example.com/valid.png"],
        )

    def test_extract_page_data_nested_elements(self):
        html = """
        <h1>Hello <span>World</span></h1>
        <p>This is <strong>important</strong> text.</p>
        """

        actual = extract_page_data(html, "https://example.com")

        self.assertEqual(actual["heading"], "Hello World")
        self.assertEqual(
            actual["first_paragraph"],
            "This is important text.",
        )

    def test_extract_page_data_malformed_html(self):
        html = """
        <html><body>
        <h1>Broken HTML
        <p>Some paragraph</p>
        <a href="/link">Link
        </body>
        """

        actual = extract_page_data(html, "https://example.com")

        self.assertEqual(
            actual["outgoing_links"],
            ["https://example.com/link"],
        )
        self.assertEqual(actual["url"], "https://example.com")


if __name__ == "__main__":
    unittest.main()
