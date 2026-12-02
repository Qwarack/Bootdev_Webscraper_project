import asyncio
import sys

from crawl import crawl_site_async


async def main():
    CLI_ARG_COUNT = len(sys.argv)

    if CLI_ARG_COUNT < 2:
        print("no website provided")
        sys.exit(1)

    if CLI_ARG_COUNT > 2:
        print("too many arguments provided")
        sys.exit(1)

    base_url = sys.argv[1]

    print(f"starting crawl of: {base_url}")

    try:
        page_data = await crawl_site_async(base_url)
    except Exception as e:
        print(f"Error fetching HTML from {base_url}: {str(e)}")
        sys.exit(1)

    print(f"=== For: {base_url} ===")
    print(f"Scraped: {len(page_data)} pages")

    for page in page_data.values():
        print(f"----- {page['url']} -----")
        print(page)


if __name__ == "__main__":
    asyncio.run(main())
