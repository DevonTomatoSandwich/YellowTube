import tkinter as tk
from threading import Thread
import sys
from yt_dlp import YoutubeDL
from enum import Enum
from ydl_options import *

# todo issue with playlist highlighting
# the downloads line with percentage progress is printing on the same line and should print to new line
# when clicking on it it glitches maybe write to log to see what is happening maybe carriage return is not allowed
# account for carriage return first before investigating

# todo when downloading timers playlist i get this in console
# WARNING: [youtube:tab] Unable to recognize playlist. Downloading just video ojFsmDqj9VI
# private playlists should show a warning too. as this is not showing in text output i dont think
# i just changed this to a public playlist


class AudioType(Enum):
    single = 1
    playlist = 2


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

        # Disable the button to prevent multiple clicks
        self.app.download_button.config(state=tk.DISABLED)

        # Show loading spinner
        self.app.download_spinner.grid(row=0, column=2, sticky=tk.EW)

        old_stdout = sys.stdout
        redirect = Redirect(self.app.output_queue)
        sys.stdout = redirect

        self.app.output_queue.put(
            f"Started getting info for the {self.audio_type.name} track\n"
        )

        with YoutubeDL(self.get_ydl_options()) as ydl:
            ydl.download([self.url])

        self.app.output_queue.put(
            f"{self.audio_type.name} output to {self.output_dir}\n"
        )
        self.app.output_queue.put(f"Finished !!!")

        sys.stdout = old_stdout
        # todo redirect errors?

        # Hide loading spinner
        self.app.download_spinner.grid_forget()

        # Enable the button again
        self.app.download_button.config(state=tk.NORMAL)


class Redirect:
    def __init__(self, output_queue):
        self.output_queue = output_queue

    def write(self, message):
        self.output_queue.put(message)

    def flush(self):
        pass
