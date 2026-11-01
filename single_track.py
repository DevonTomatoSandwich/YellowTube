import sys
from pathlib import Path
from yt_dlp import YoutubeDL


# todo docstrings
# todo can i get ffmpeg logs too? if so live logs may be better
def download(url, output_dir, download_hook):

    # all info can be found in https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/YoutubeDL.py#L230

    # def hook(d):
    #     return my_hook(d, log)

    ydl_opts = {
        "final_ext": "mp3",
        # FORMAT
        # Video format code. see "FORMAT SELECTION" for more details.
        # https://github.com/yt-dlp/yt-dlp/tree/master#format-selection-examples
        # Similarly, if ffmpeg is unavailable, or if you
        # use yt-dlp to stream to stdout (-o -), the default
        # becomes -f best/bestvideo+bestaudio. 2322
        # By default, yt-dlp tries to download the best available quality if you don't pass any options
        "format": "bestaudio",
        # Do not verify SSL certificates
        "nocheckcertificate": True,
        # Download single video instead of a playlist if in doubt.
        "noplaylist": True,
        # Dictionary of templates for output names. Allowed keys
        # are 'default' and the keys of OUTTMPL_TYPES (in utils/_utils.py).
        # For compatibility with youtube-dl, a single string can also be used
        "outtmpl": {"default": f"{output_dir}/%(title)s.%(ext)s"},
        # I suppose this comes from extract-audio in the cli
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "nopostoverwrites": False,
                "preferredcodec": "mp3",
                "preferredquality": "5",
            }
        ],
        # Added to Output progress bar as new lines, maybe not needed
        "progress_with_newline": True,
        "progress_hooks": [download_hook],
    }

    old_stdout = sys.stdout
    redirect = Redirect()
    sys.stdout = redirect

    print(f"Started getting info for the single track")

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print(f"\nfile output to {output_dir}")
    print(f"Finished !!!")

    sys.stdout = old_stdout

    return redirect.output


# def my_hook(d, log):
#     """
#     arg d is a dictionary with the entries
#         * status: One of "downloading", "error", or "finished".
#                     Check this first and ignore unknown values.
#         * info_dict: The extracted info_dict

#         If status is one of "downloading", or "finished", the
#         following properties may also be present:
#         * filename: The final filename (always present)
#         * tmpfilename: The filename we're currently writing to
#         * downloaded_bytes: Bytes on disk
#         * total_bytes: Size of the whole file, None if unknown
#         * total_bytes_estimate: Guess of the eventual file size,
#                                 None if unavailable.
#         * elapsed: The number of seconds since download started.
#         * eta: The estimated time in seconds, None if unknown
#         * speed: The download speed in bytes/second, None if
#                 unknown
#         * fragment_index: The counter of the currently
#                             downloaded video fragment.
#         * fragment_count: The number of fragments (= individual
#                             files that will be merged)

#         Progress hooks are guaranteed to be called at least once
#         (with status "finished") if the download is successful.
#     """
#     if d["status"] == "finished" or d["status"] == "downloading":
#         log(f"bytes={d["downloaded_bytes"]}/{d["total_bytes"]}")

#     if d["status"] == "finished":
#         log("Done downloading, now post-processing ...")

#     if d["status"] == "error":
#         log("An error was detected, error info: <<<<<<<<<")
#         log(d["info_dict"])
#         log(">>>>>>>>> end error info")


class Redirect:

    def __init__(self):
        self.output = ""

    def write(self, message):
        self.output += message

    def flush(self):
        pass


"""
args are:
- url
- output_dir
"""
if __name__ == "__main__":
    print("running single_track from command line")

    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    url = sys.argv[1]
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.cwd() / "downloads"
    output_dir.mkdir(parents=True, exist_ok=True)

    def dummy_hook(d):
        pass

    download(url, output_dir, dummy_hook)
