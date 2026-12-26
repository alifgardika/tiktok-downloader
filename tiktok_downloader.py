#!/usr/bin/env python3
"""Download all videos from a public TikTok profile.

Just run it and type a username or profile link. Pick how to zip:
all videos in 1 zip, or parts of 50 / 100 videos per zip.

Examples:
    python tiktok_downloader.py
    python tiktok_downloader.py @akanechavess
    python tiktok_downloader.py https://www.tiktok.com/@akanechavess --part-size 50
    python tiktok_downloader.py akanechavess --part-size 0      # 1 zip for all
    python tiktok_downloader.py akanechavess --part-size 25     # custom
    python tiktok_downloader.py akanechavess --list-only        # dry run, count only

Resume: run the same command again. Finished videos are skipped
(archive.txt) and finished zip parts are kept.

Needs yt-dlp:  pip install yt-dlp   (or: pip install -r requirements.txt)
Public profiles only. Respect the creator's rights and TikTok's terms.
"""

import argparse
import pathlib
import re
import subprocess
import sys
import zipfile


def ensure_yt_dlp() -> bool:
    try:
        import yt_dlp  # noqa: F401
        return True
    except ImportError:
        pass
    print("yt-dlp is not installed.")
    answer = input("Install it now with pip? [Y/n] ").strip().lower()
    if answer in ("", "y", "yes"):
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp"]
        )
        if result.returncode == 0:
            return True
    print("Install it manually, then run again:")
    print(f"    {sys.executable} -m pip install yt-dlp")
    return False


def parse_username(value: str) -> str:
    value = value.strip()
    match = re.search(r"tiktok\.com/@([A-Za-z0-9._]+)", value)
    if match:
        return match.group(1)
    return value.lstrip("@").split("/")[0].split("?")[0]


def list_video_urls(profile_url: str, limit: int | None) -> list[str]:
    cmd = [sys.executable, "-m", "yt_dlp", "--flat-playlist",
           "--print", "url", "--no-warnings"]
    if limit:
        cmd += ["--playlist-end", str(limit)]
    cmd.append(profile_url)
    result = subprocess.run(cmd, capture_output=True, text=True)
    urls = [line.strip() for line in result.stdout.splitlines()
            if line.strip().startswith("http")]
    if not urls and result.stderr.strip():
        print(result.stderr.strip().splitlines()[-1], file=sys.stderr)
    return urls


def download_chunk(urls: list[str], base: pathlib.Path) -> list[pathlib.Path]:
    videos = base / "videos"
    before = set(videos.glob("*.mp4"))
    cmd = [sys.executable, "-m", "yt_dlp",
           "--download-archive", str(base / "archive.txt"),
           "-o", str(videos / "%(id)s.%(ext)s"),
           "--no-overwrites", "--ignore-errors", "--no-warnings",
           *urls]
    subprocess.run(cmd)
    return sorted(set(videos.glob("*.mp4")) - before)


def zip_files(files: list[pathlib.Path], zip_path: pathlib.Path) -> None:
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as archive:
        for file in files:
            archive.write(file, file.name)


def ask_part_size() -> int:
    print("How do you want the zip files?")
    print("  1) All videos in 1 zip")
    print("  2) Parts of 50 videos per zip")
    print("  3) Parts of 100 videos per zip")
    print("  4) Custom part size")
    choice = input("Pick 1, 2, 3 or 4 [2]: ").strip() or "2"
    if choice == "4":
        while True:
            value = input("Videos per zip: ").strip()
            if value.isdigit() and int(value) > 0:
                return int(value)
            print("Enter a positive number, e.g. 25")
    return {"1": 0, "2": 50, "3": 100}.get(choice, 50)


def ask_int(prompt: str, default: int) -> int:
    while True:
        value = input(prompt).strip()
        if not value:
            return default
        if value.isdigit():
            return int(value)
        print("Enter a number, 0 or more.")


def ask_yes_no(prompt: str, default: bool = False) -> bool:
    suffix = "[Y/n]" if default else "[y/N]"
    value = input(f"{prompt} {suffix} ").strip().lower()
    if not value:
        return default
    return value in ("y", "yes")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download all videos from a public TikTok profile.")
    parser.add_argument("profile", nargs="?",
                        help="TikTok username or profile link, e.g. @akanechavess")
    parser.add_argument("--part-size", type=int,
                        help="videos per zip: 0 = all in 1 zip, or any number e.g. 25, 50, 100")
    parser.add_argument("--output", default=".",
                        help="folder to save into (default: current folder)")
    parser.add_argument("--list-only", action="store_true",
                        help="dry run: only list/count videos, download nothing")
    parser.add_argument("--limit", type=int,
                        help="only consider the first N videos (for testing)")
    args = parser.parse_args()

    interactive = len(sys.argv) == 1
    if args.part_size is not None and args.part_size < 0:
        parser.error("--part-size must be 0 or more")
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be 0 or more")
    profile = args.profile or input(
        "TikTok username or profile link: ").strip()
    if interactive:
        args.part_size = ask_part_size()
        args.output = input("Output folder [.]: ").strip() or "."
        limit = ask_int("Limit videos (0 = all) [0]: ", 0)
        args.limit = limit or None
        args.list_only = ask_yes_no("List only, download nothing?")
    if not profile:
        print("No username given.")
        return 2
    username = parse_username(profile)
    profile_url = f"https://www.tiktok.com/@{username}"

    if not ensure_yt_dlp():
        return 1

    print(f"Listing videos from @{username} ...")
    urls = list_video_urls(profile_url, args.limit)
    print(f"Found {len(urls)} videos.")
    if not urls:
        print("Nothing found. Check the username, or the profile may be private.")
        return 1
    if args.list_only:
        for url in urls[:10]:
            print(" ", url)
        if len(urls) > 10:
            print(f"  ... and {len(urls) - 10} more")
        return 0

    part_size = args.part_size if args.part_size is not None else ask_part_size()
    base = pathlib.Path(args.output) / f"tiktok-{username}"
    (base / "videos").mkdir(parents=True, exist_ok=True)
    (base / "urls.txt").write_text("\n".join(urls) + "\n", encoding="utf-8")

    if part_size == 0:
        chunks = [urls]
    else:
        chunks = [urls[i:i + part_size] for i in range(0, len(urls), part_size)]

    total = 0
    for index, chunk in enumerate(chunks, start=1):
        if part_size == 0:
            zip_path = base / f"{username}-all.zip"
        else:
            zip_path = base / f"part-{index:02d}.zip"
        if zip_path.exists():
            print(f"[{index}/{len(chunks)}] {zip_path.name} already exists, skip.")
            continue
        print(f"[{index}/{len(chunks)}] Downloading {len(chunk)} videos ...")
        download_chunk(chunk, base)
        # Include files from an earlier interrupted run of this chunk.
        chunk_ids = {url.rstrip("/").split("/")[-1] for url in chunk}
        files = sorted(f for f in (base / "videos").glob("*.mp4")
                       if f.stem in chunk_ids)
        if not files:
            print(f"[{index}/{len(chunks)}] No videos downloaded, zip skipped.")
            continue
        zip_files(files, zip_path)
        total += len(files)
        size_mb = zip_path.stat().st_size / 1_000_000
        print(f"[{index}/{len(chunks)}] {zip_path.name} done: "
              f"{len(files)} videos, {size_mb:.0f} MB")

    print(f"All done. {total} videos zipped in {base}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
