import asyncio
import sys

from crawl import crawl_site_async
from json_report import write_json_report


async def main():
    CLI_ARG_COUNT = len(sys.argv)

    if CLI_ARG_COUNT < 2:
        print("no website provided")
        sys.exit(1)

    if CLI_ARG_COUNT > 4:
        print("too many arguments provided")
        sys.exit(1)

    base_url = sys.argv[1]
    try:
        max_concurrency = int(sys.argv[2]) if CLI_ARG_COUNT > 2 else 2
        max_pages = int(sys.argv[3]) if CLI_ARG_COUNT > 3 else 100
        if max_concurrency < 1 or max_pages < 1:
            raise ValueError
    except ValueError:
        print("max_concurrency and max_pages must be positive integers")
        sys.exit(1)

    print(f"starting crawl of: {base_url}")

    try:
        page_data = await crawl_site_async(
            base_url, max_concurrency=max_concurrency, max_pages=max_pages
        )
    except Exception as e:
        print(f"Error fetching HTML from {base_url}: {str(e)}")
        sys.exit(1)

    print(f"=== For: {base_url} ===")
    print(f"Scraped: {len(page_data)} pages")

    # for page in page_data.values():
    #     print(f"----- {page['url']} -----")
    #     print(page)

    write_json_report(page_data=page_data)


if __name__ == "__main__":
    asyncio.run(main())
