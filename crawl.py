import asyncio
from typing import TypedDict
from urllib.parse import urljoin, urlsplit

import aiohttp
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


class AsyncCrawler:
    def __init__(self, base_url: str, max_concurrency=2, max_pages=100) -> None:
        self.base_url = base_url
        self.base_domain = urlsplit(base_url).hostname
        self.page_data: dict[str, PageData] = {}
        self.visited = set()
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session: None | aiohttp.ClientSession = None
        self.max_pages: int = max_pages
        self.should_stop: bool = False
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop:
                return False

            if len(self.visited) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                return False

            if normalized_url in self.visited:
                return False

            self.visited.add(normalized_url)
            return True

    async def get_html(self, url: str) -> str | None:
        try:
            async with self.session.get(
                url, headers={"User-Agent": "BootCrawler/1.0"}
            ) as response:
                if response.status > 399:
                    print(f"got HTTP error: {response.status} {response.reason}")
                    return None

                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    print(f"got non-HTML response: {content_type}")
                    return None

                return await response.text()
        except Exception as e:
            print(f"network error while fetching {url}: {e}")
            return None

    async def crawl_page(self, current_url: str | None = None) -> None:
        if self.should_stop:
            return

        current_url = current_url or self.base_url

        # Stay within the original domain
        if urlsplit(current_url).hostname != self.base_domain:
            return

        normalized_url = normalize_url(current_url)

        # Avoid crawling the same page twice
        if not await self.add_page_visit(normalized_url):
            return

        print(f"Crawling: {current_url}")

        try:
            async with self.semaphore:
                html = await self.get_html(current_url)
                if not html:
                    return

                extracted_data = extract_page_data(html, current_url)
        except Exception as exc:
            print(f"Failed to crawl {current_url}: {exc}")
            return

        async with self.lock:
            self.page_data[normalized_url] = extracted_data

        tasks = []
        try:
            for link in extracted_data["outgoing_links"]:
                task = asyncio.create_task(self.crawl_page(link))
                tasks.append(task)
                self.all_tasks.add(task)

            if tasks:
                await asyncio.gather(*tasks)

        finally:
            for executed_task in tasks:
                self.all_tasks.discard(executed_task)

    async def crawl(self):
        await self.crawl_page(self.base_url)
        return self.page_data


async def crawl_site_async(url: str, max_concurrency, max_pages):
    async with AsyncCrawler(
        url, max_concurrency=max_concurrency, max_pages=max_pages
    ) as crawler:
        website_html = await crawler.crawl()

        return website_html
