import yt_dlp

# All info can be found in https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/YoutubeDL.py#L230


def get_single_ydl_options(output_dir):
    return {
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
        # note dont use track id here as it is always 1
        "outtmpl": {"default": f"{output_dir}/%(title)s.%(ext)s"},
        # I suppose this comes from extract-audio in the cli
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
            {
                # Below removes year from the track(s) since it comes from the upload date which is wrong half the time
                # it is the equivalent of --parse-metadata ":(?P<meta_date>)"
                "actions": [
                    (
                        yt_dlp.postprocessor.metadataparser.MetadataParserPP.interpretter,
                        "",
                        "(?P<meta_date>)",
                    )
                ],
                "key": "MetadataParser",
                "when": "pre_process",
            },
        ],
        "writethumbnail": True,
        # Added to Output progress bar as new lines, maybe not needed
        "progress_with_newline": True,
    }


def get_playlist_ydl_options(output_dir):
    return {
        "final_ext": "mp3",
        "format": "bestaudio/best",
        "ignoreerrors": True,
        # Download playlist instead of a single if in doubt.
        "noplaylist": False,
        "outtmpl": {
            "default": f"{output_dir}/%(autonumber)03d %(title)s.%(ext)s",
            "pl_thumbnail": "",
        },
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
            {
                # Below removes year from the track(s) since it comes from the upload date which is wrong half the time
                # it is the equivalent of --parse-metadata ":(?P<meta_date>)"
                "actions": [
                    (
                        yt_dlp.postprocessor.metadataparser.MetadataParserPP.interpretter,
                        "",
                        "(?P<meta_date>)",
                    )
                ],
                "key": "MetadataParser",
                "when": "pre_process",
            },
        ],
        "writethumbnail": True,
    }
