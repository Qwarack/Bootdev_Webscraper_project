from typing import TypedDict
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup, Tag


class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]


def normalize_url(input_url: str) -> str:
    split_url = urlsplit(input_url)
    if split_url.hostname is None:
        raise ValueError("Invalid URL passed")

    parsed_path = split_url.path.removesuffix("/")
    return split_url.hostname + parsed_path


def get_heading_from_html(html: str) -> str:
    parsed_html: BeautifulSoup = BeautifulSoup(html, "html.parser")

    header_1 = parsed_html.find("h1")
    header_2 = parsed_html.find("h2")

    header_in_file = header_1 if header_1 else header_2

    return (
        header_in_file.get_text(" ", strip=True)
        if isinstance(header_in_file, Tag)
        else ""
    )


def get_first_paragraph_from_html(html: str) -> str:
    parsed_html = BeautifulSoup(html, "html.parser")

    main_body = parsed_html.find("main")
    body_to_search = main_body if main_body else parsed_html
    first_paragraph = body_to_search.find("p")

    return (
        first_paragraph.get_text(" ", strip=True)
        if isinstance(first_paragraph, Tag)
        else ""
    )


def get_urls_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    return [urljoin(base_url, tag["href"]) for tag in soup.select("a[href]")]


def get_images_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    return [urljoin(base_url, tag["src"]) for tag in soup.select("img[src]")]


def extract_page_data(html: str, page_url: str) -> PageData:
    result = {}

    result["url"] = page_url
    result["heading"] = get_heading_from_html(html)
    result["first_paragraph"] = get_first_paragraph_from_html(html)
    result["outgoing_links"] = get_urls_from_html(html, page_url)
    result["image_urls"] = get_images_from_html(html, page_url)

    return result


def get_html(url: str) -> str:
    try:
        response = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
    except Exception as e:
        raise Exception(f"network error while fetching {url}: {e}")

    if response.status_code > 399:
        raise Exception(f"got HTTP error: {response.status_code} {response.reason}")

    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type:
        raise Exception(f"got non-HTML response: {content_type}")

    return response.text
