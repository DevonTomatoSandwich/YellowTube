import sys
import tkinter as tk
from threading import Thread
from enum import Enum
from yt_dlp import YoutubeDL

# Custom
from ydl_options import *


# todo medium threading.Thread might be easier to use here like https://stackoverflow.com/a/73113311/9713633
class DownloadThread(Thread):
    def __init__(self, app, url, output_dir, audio_type):
        super().__init__()
        self.app = app
        self.url = url
        self.output_dir = output_dir
        self.audio_type = audio_type

    def get_ydl_options(self):
        match self.audio_type:
            case AudioType.single:
                return get_single_ydl_options(self.output_dir)
            case AudioType.playlist:
                return get_playlist_ydl_options(self.output_dir)

    def run(self):

        # Disable all buttons to prevent multiple clicks
        self.app.download_button.config(state=tk.DISABLED)
        self.app.settings_button.config(state=tk.DISABLED)
        self.app.about_button.config(state=tk.DISABLED)

        # Show loading spinner
        self.app.gif.start()
        self.app.gif.pack()

        # todo medium you may not need to redirect stdout and stderr see https://github.com/yt-dlp/yt-dlp#adding-logger-and-progress-hook
        # todo medium if you do need these 2 lines below (do above to-do first) maybe you just need stdout and set params['logtostderr']=true https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/YoutubeDL.py#L664
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        redirect = Redirect(self.app.output_queue)
        sys.stdout = redirect
        sys.stderr = redirect

        self.app.output_queue.put(
            f"Started getting info for the {self.audio_type.name} track\n"
        )

        try:
            with YoutubeDL(self.get_ydl_options()) as ydl:
                ydl.download([self.url])

            self.app.output_queue.put(f"Finished !!!")
        except Exception as e:
            self.app.log(f"YellowTube caught exception in ydl download {e}")
            pass  # Errors will be redirected using Redirect

        sys.stdout = old_stdout
        sys.stderr = old_stderr

        # Hide loading spinner
        self.app.gif.stop()
        self.app.gif.pack_forget()

        # Enable the buttons again
        self.app.download_button.config(state=tk.NORMAL)
        self.app.settings_button.config(state=tk.NORMAL)
        self.app.about_button.config(state=tk.NORMAL)


class AudioType(Enum):
    single = 1
    playlist = 2


class Redirect:
    def __init__(self, output_queue):
        self.output_queue = output_queue

    def write(self, message):
        self.output_queue.put(message)

    def flush(self):
        pass
