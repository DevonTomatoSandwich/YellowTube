import sys
from pathlib import Path
from yt_dlp import YoutubeDL


def download(url, output_dir, download_hook):
    # todo implement playlist functionality

    # Mostly generated from (cli_to_api.py is in yt-dlp repo in dev tools)
    # python cli_to_api.py --extract-audio --audio-format mp3 --audio-quality 320 --embed-thumbnail --add-metadata --output "xxx\xxx" --ignore-errors --no-playlist-reverse --progress --yes-playlist
    ydl_opts = {
        "final_ext": "mp3",
        "format": "bestaudio/best",
        "ignoreerrors": True,
        # Download playlist instead of a single if in doubt.
        "noplaylist": False,
        "outtmpl": {"default": f"{output_dir}/%(title)s.%(ext)s", "pl_thumbnail": ""},
        "playlistreverse": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "nopostoverwrites": False,
                "preferredcodec": "mp3",
                "preferredquality": "320",
            },
            {
                "add_chapters": True,
                "add_infojson": "if_exists",
                "add_metadata": True,
                "key": "FFmpegMetadata",
            },
            {"already_have_thumbnail": False, "key": "EmbedThumbnail"},
        ],
        "writethumbnail": True,
        "progress_hooks": [download_hook],
    }

    old_stdout = sys.stdout
    redirect = Redirect()
    sys.stdout = redirect

    print(f"Started getting info for the playlist")

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print(f"\nfiles output to {output_dir}")
    print(f"Finished !!!")

    sys.stdout = old_stdout

    return redirect.output


# todo make common, maybe a downloader class for single and playlist
class Redirect:

    def __init__(self):
        self.output = ""

    def write(self, message):
        self.output += message

    def flush(self):
        pass


# todo common like above
"""
args are:
- url
- output_dir
"""
if __name__ == "__main__":
    print("running playlist from command line")

    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    url = sys.argv[1]
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.cwd() / "downloads"
    output_dir.mkdir(parents=True, exist_ok=True)

    def dummy_hook(d):
        pass

    download(url, output_dir, dummy_hook)
