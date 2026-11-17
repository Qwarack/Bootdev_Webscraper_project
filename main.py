import sys

from crawl import get_html


def main():
    CLI_ARG_COUNT = len(sys.argv)

    if CLI_ARG_COUNT < 2:
        print("no website provided")
        sys.exit(1)

    if CLI_ARG_COUNT > 2:
        print("too many arguments provided")
        sys.exit(1)

    BASE_URL = sys.argv[1]

    print(f"starting crawl of: {BASE_URL}")

    try:
        html = get_html(BASE_URL)
    except Exception as e:
        print(f"Error fetching HTML from {BASE_URL}: {str(e)}")
        sys.exit(1)

    print(html)


if __name__ == "__main__":
    main()
