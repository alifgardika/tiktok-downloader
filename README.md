# TikTok Profile Downloader

Download all videos from a public TikTok profile into zip files.
Type a username or profile link, pick how to zip, done.

- All videos in **1 zip**, or parts of **50** / **100** videos per zip
- **Resume**: run again and finished videos/parts are skipped
- Single Python file, only dependency is [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- Public profiles only, no login needed

## Install

You need Python 3.10 or newer: https://www.python.org/downloads/
(On Windows, tick "Add Python to PATH" during install.)

```bash
git clone https://github.com/alifgardika/tiktok-downloader.git
cd tiktok-downloader
pip install -r requirements.txt
```

No git? Download the ZIP from GitHub (Code > Download ZIP), extract it,
then open a terminal in that folder and run the pip line above.
If yt-dlp is missing, the script offers to install it for you.

## Run

Interactive (it asks for the username and zip choice):

```bash
python tiktok_downloader.py
```

Windows, if `python` does not work, use `py` instead:

```bat
py tiktok_downloader.py
```

Direct, with options:

```bash
# 50 videos per zip (part-01.zip, part-02.zip, ...)
python tiktok_downloader.py @akanechavess --part-size 50

# 100 videos per zip
python tiktok_downloader.py https://www.tiktok.com/@akanechavess --part-size 100

# everything in 1 zip
python tiktok_downloader.py akanechavess --part-size 0

# dry run: only count the videos, download nothing
python tiktok_downloader.py @akanechavess --list-only

# save into another folder
python tiktok_downloader.py @akanechavess --part-size 50 --output D:\Downloads
```

Output goes to `tiktok-<username>/` with the zip parts, a `videos/`
folder with the raw MP4s, `urls.txt`, and `archive.txt` (the resume list).

Interrupted halfway? Just run the same command again. Finished zip
parts are kept and already-downloaded videos are skipped.

## Notes

- Only public profiles work. Private or deleted videos are skipped.
- TikTok sometimes rate-limits. If downloads slow down or fail,
  wait a bit and run again, resume picks up where it stopped.
- Respect the creator's rights and TikTok's terms of service.
  Downloading does not give you rights to repost someone else's videos.

## License

MIT
