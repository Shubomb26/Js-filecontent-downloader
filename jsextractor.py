#!/usr/bin/env python3

import argparse
import requests
import os
import time
from concurrent.futures import ThreadPoolExecutor
import jsbeautifier

# ----------------------------
# Banner
# ----------------------------
def banner():
    print(r"""
     ██╗ ███████╗ ██████╗ ██████╗ ██╗     ██╗     ███████╗ ██████╗████████╗
     ██║ ██╔════╝██╔════╝██╔═══██╗██║     ██║     ██╔════╝██╔════╝╚══██╔══╝
     ██║ ███████╗██║     ██║   ██║██║     ██║     █████╗  ██║        ██║
██   ██║ ╚════██║██║     ██║   ██║██║     ██║     ██╔══╝  ██║        ██║
╚█████╔╝ ███████║╚██████╗╚██████╔╝███████╗███████╗███████╗╚██████╗   ██║
 ╚════╝  ╚══════╝ ╚═════╝ ╚═════╝ ╚══════╝╚══════╝╚══════╝ ╚═════╝   ╚═╝
    """)

# ----------------------------
# Download JS (with retry + headers)
# ----------------------------
def download(url, idx, temp_dir, timeout, cookies):
    # Skip noisy domains
    if "googletagmanager.com" in url:
        return None

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": f"{url.split('/')[0]}//{url.split('/')[2]}",
        "Connection": "keep-alive"
    }

    for attempt in range(3):
        try:
            r = requests.get(url, headers=headers, cookies=cookies, timeout=timeout)

            if r.status_code == 200 and r.text.strip():
                filename = os.path.join(temp_dir, f"{idx}.js")
                with open(filename, "w", encoding="utf-8", errors="ignore") as f:
                    f.write(r.text)
                return (url, filename)

            elif r.status_code in [403, 429]:
                print(f"[!] Blocked ({attempt+1}/3): {url}")
                time.sleep(2)

            else:
                print(f"[!] Failed ({r.status_code}): {url}")
                return None

        except Exception as e:
            print(f"[!] Error: {url} -> {e}")
            time.sleep(2)

    return None

# ----------------------------
# Beautify (Python)
# ----------------------------
def beautify(inp, out):
    try:
        with open(inp, "r", errors="ignore") as f:
            data = f.read()

        opts = jsbeautifier.default_options()
        opts.indent_size = 2

        beautified = jsbeautifier.beautify(data, opts)

        with open(out, "w", encoding="utf-8") as f:
            f.write(beautified)

    except Exception as e:
        print(f"[!] Beautify failed: {inp} ({e})")

        with open(inp, "r", errors="ignore") as f:
            data = f.read()
        with open(out, "w", encoding="utf-8") as f:
            f.write(data)

# ----------------------------
# Parse cookies
# ----------------------------
def parse_cookies(cookie_str):
    cookies = {}
    if cookie_str:
        for c in cookie_str.split(";"):
            if "=" in c:
                k, v = c.strip().split("=", 1)
                cookies[k] = v
    return cookies

# ----------------------------
# Main
# ----------------------------
def main():
    parser = argparse.ArgumentParser(
        description="JS Collector CLI - Download, Beautify, Merge JS files",
        epilog="Example: python jscollector.py -i JS_URIs.txt -o result.txt -t 5"
    )

    parser.add_argument("-i", "--input", required=True, help="Input file with JS URLs")
    parser.add_argument("-o", "--output", default="output.txt", help="Output file")
    parser.add_argument("-t", "--threads", type=int, default=3, help="Threads (lower = less blocking)")
    parser.add_argument("--timeout", type=int, default=15, help="Request timeout")
    parser.add_argument("--cookies", help="Session cookies (optional)")

    args = parser.parse_args()

    banner()

    if not os.path.exists(args.input):
        print(f"[ERROR] File not found: {args.input}")
        return

    cookies = parse_cookies(args.cookies)

    temp_dir = "temp_js"
    os.makedirs(temp_dir, exist_ok=True)

    with open(args.input) as f:
        urls = [u.strip() for u in f if u.strip()]

    print(f"[+] Loaded {len(urls)} URLs")

    results = []

    # ----------------------------
    # Download (threads)
    # ----------------------------
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = []
        for i, url in enumerate(urls):
            futures.append(executor.submit(download, url, i, temp_dir, args.timeout, cookies))

        for f in futures:
            res = f.result()
            if res:
                results.append(res)

    print(f"[+] Downloaded {len(results)} JS files")

    # ----------------------------
    # Beautify + Merge
    # ----------------------------
    with open(args.output, "w", encoding="utf-8") as out:
        for url, file in results:
            beautified_file = file.replace(".js", "_b.js")
            beautify(file, beautified_file)

            out.write("=" * 80 + "\n")
            out.write(f"URL: {url}\n")
            out.write("=" * 80 + "\n\n")

            with open(beautified_file, "r", errors="ignore") as bf:
                out.write(bf.read())

            out.write("\n\n\n")

    print(f"[✔] Output saved: {args.output}")

# ----------------------------
if __name__ == "__main__":
    main()