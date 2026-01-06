#!/usr/bin/env python3

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

def parse_indexes(file_path):
    """Parse Common Crawl indexes from info.txt"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    indexes = re.findall(r'<option value="([^"]+)"', content)
    return indexes

def fetch_urls(index, url_pattern):
    """Fetch URLs for a given index and pattern"""
    query = urllib.parse.urlencode({'url': url_pattern, 'output': 'json'})
    url = f"https://index.commoncrawl.org/{index}-index?{query}"
    urls = set()
    try:
        with urllib.request.urlopen(url, timeout=300) as response:
            for line in response:
                line = line.decode('utf-8').strip()
                if line:
                    data = json.loads(line)
                    if 'url' in data:
                        urls.add(data['url'])
    except urllib.error.URLError as e:
        print(f"Error fetching {index}: {e}", file=sys.stderr)
    except json.JSONDecodeError as e:
        print(f"JSON error in {index}: {e}", file=sys.stderr)
    except Exception as e:
        print(f"Unexpected error for {index}: {e}", file=sys.stderr)
    return urls

def main():
    parser = argparse.ArgumentParser(description='Fetch unique URLs from Common Crawl indexes matching a pattern')
    parser.add_argument('url_pattern', help='URL pattern, e.g. "*.tesla.com/*"')
    parser.add_argument('--info-file', default='/opt/my-tools/common-crawl/info.txt', help='Path to info.txt (default: %(default)s)')
    parser.add_argument('-o', '--output', help='Output file for unique URLs (default: stdout)')
    args = parser.parse_args()

    indexes = parse_indexes(args.info_file)
    if not indexes:
        print("No indexes found in info.txt", file=sys.stderr)
        sys.exit(1)

    all_urls = set()
    total_indexes = len(indexes)
    for i, index in enumerate(indexes, 1):
        print(f"Fetching {i}/{total_indexes}: {index}...", file=sys.stderr)
        urls = fetch_urls(index, args.url_pattern)
        all_urls.update(urls)

    if all_urls:
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                for url in sorted(all_urls):
                    f.write(url + '\n')
            print(f"\nURLs saved to {args.output}", file=sys.stderr)
        else:
            for url in sorted(all_urls):
                print(url)
        print(f"Found {len(all_urls)} unique URLs.", file=sys.stderr)
    else:
        print("No URLs found.", file=sys.stderr)

if __name__ == '__main__':
    main()
