import tkinter as tk
from tkinter import filedialog as fd
from datetime import datetime
from loading_label import LoadingLabel
import queue

# todo better way to download classes like below?
from DownloadThread import DownloadThread, AudioType
from AudioChoiceModal import AudioChoiceModal
import tkinter.font as tkFont
from enum import Enum

# todo sort imports


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        # Fonts
        self.headingFont = tkFont.Font(
            family="Helvetica", size=16, weight=tkFont.BOLD, underline=1
        )
        self.normalFont = tkFont.Font(family="Helvetica", size=12, weight=tkFont.NORMAL)
        self.entryFont = tkFont.Font(family="Helvetica", size=10, weight=tkFont.NORMAL)

        # Setting window properties
        self.title("YellowTube Music Downloader :)")
        self.background_color = "yellow2"
        self.configure(background=self.background_color)

        # Window size
        width = 800
        height = 400
        self.minsize(width, height)
        # Window position
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        center_x = (screen_width // 2) - (width // 2)
        center_y = (screen_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{center_x}+{center_y}")

        # Youtube url frame
        youtube_frame = tk.Frame(
            self, width=width, height=100, bg=self.background_color
        )
        youtube_frame.pack(fill=tk.BOTH, side=tk.TOP)

        # Youtube url label
        youtubeLabel = tk.Label(
            youtube_frame,
            text="YouTube Url:",
            font=self.normalFont,
            bg=self.background_color,
        )
        youtubeLabel.pack(side=tk.LEFT, anchor="w")

        # Youtube url edit
        entry_text = tk.StringVar()
        self.youtubeEntry = tk.Entry(
            youtube_frame,
            width=200,
            font=self.entryFont,
            bg=self.background_color,
            textvariable=entry_text,
        )
        self.youtubeEntry.pack(side=tk.LEFT, anchor="w", padx=5)
        entry_text.set(
            "https://www.youtube.com/watch?v=ojFsmDqj9VI&list=PLOg2MGjfKpDU"
        )  # todo last set as blank

        # Download frame (including spinner)
        download_grid_frame = tk.Frame(
            self, width=250, height=40, bg=self.background_color
        )
        download_grid_frame.pack()
        download_grid_frame.grid_columnconfigure(0, uniform=1)
        download_grid_frame.grid_columnconfigure(1, uniform=3)
        download_grid_frame.grid_columnconfigure(2, uniform=1)

        # Download button
        self.download_button = tk.Button(
            download_grid_frame,
            text="Download",
            command=self.on_download_click,
            font=self.normalFont,
            bg=self.background_color,
        )
        self.download_button.grid(row=0, column=1, sticky=tk.NSEW)

        # Download Spinner
        self.download_spinner = LoadingLabel(
            download_grid_frame, width=30, height=30, bg=self.background_color
        )

        # Output Frame (with Text and Scrollbar)
        frame = tk.Frame(self, bg=self.background_color)
        frame.pack(expand=True, fill="both")

        # Output Text
        self.text = tk.Text(frame, bg=self.background_color)
        # Map for lines that start with a prefix to the highlight color
        self.highlights = {
            "[youtube]": "orange",
            "[youtube:tab]": "orange",
            "[info]": "grey",
            "[download]": "CadetBlue1",
            "[ExtractAudio]": "DarkOrchid1",  # light purple
            "Finished": "green",
        }
        for tag, background in self.highlights.items():
            self.text.tag_configure(tag, background=background, foreground="black")
        self.text.pack(side="left", fill="both", expand=True)

        # Output Scrollbar
        scrollbar = tk.Scrollbar(frame, bg=self.background_color)
        scrollbar.pack(side="right", fill="y")
        self.text["yscrollcommand"] = scrollbar.set
        scrollbar["command"] = self.text.yview

        self.line_number = 0

    def add_with_highlight(self, line, first_word):
        """Add a highlight to this line for the first word

        :param str line: All text in the line
        :param str first_word: First word in the line
        """
        start_pos = f"{self.line_number}.0"
        log(start_pos)
        end_pos = f"{self.line_number}.{len(first_word)}"
        log(end_pos)
        self.text.insert("end", f"{line}")
        self.text.tag_add(first_word, start_pos, end_pos)

    # todo sort

    def addLine(self, line):
        self.line_number += 1
        log(f"processing '{line.rstrip()}' {self.line_number}")

        first_word = line.split(" ")[0]

        if first_word in self.highlights:
            self.add_with_highlight(line, first_word)
            return

        self.text.insert("end", f"{line}")

    def process_queue(self):
        try:
            line = self.output_queue.get_nowait()
            self.addLine(line)
            # text.insert("end", line)
            # text.see("end")  # autoscroll
        except queue.Empty:
            if not self.myThread.is_alive():
                return  # stop further processing of the queue
        self.after(100, self.process_queue)

    def download(self, url, audio_type):
        output_dir = fd.askdirectory(
            title=f"Select the directory to download the {audio_type.name}"
        )
        # todo what if cancel

        # Clear text output
        self.text.delete(1.0, tk.END)
        self.line_number = 0

        self.output_queue = (
            queue.Queue()
        )  # todo read more on queue, should i destroy when done?
        self.myThread = DownloadThread(self, url, output_dir, audio_type)
        self.myThread.start()
        self.process_queue()

    def download_single(self, url):
        self.download(url, AudioType.single)

    def download_playlist(self, url):
        self.download(url, AudioType.playlist)

    def on_download_click(self):
        log("on_download_click")

        url = self.youtubeEntry.get()
        url_type = self.get_url_type(url)
        match url_type:
            case UrlType.single:
                self.download_single(url)
            case UrlType.playlist:
                self.download_playlist(url)
            case UrlType.single_and_playlist:
                log("single track and playlist were detected")

                modal = AudioChoiceModal(self, url)
                log("after modal")
                self.wait_window(modal)
                log("after wait")
            case UrlType.not_youtube:
                self.append_to_text(
                    "Error: Url was not detected as youtube, needs to contain 'www.youtube.com/'"
                )
            case UrlType.neither_single_nor_playlist:
                self.append_to_text(
                    "Error: Url could not detect a track or playlist. "
                    "Tracks must have '/watch?v=', playlists must have either '/playlist?list=' or '&list='"
                )
            case _:
                self.append_to_text(f"Url type not accounted for {url_type}")

    def get_url_type(self, url):
        if not "www.youtube.com/" in url:
            return UrlType.not_youtube
        if "/watch?v=" in url:
            if "&list=" in url:
                return UrlType.single_and_playlist
            else:
                return UrlType.single
        elif "/playlist?list=" in url:
            return UrlType.playlist
        else:
            UrlType.neither_single_nor_playlist

    # todo use more
    def append_to_text(self, message):
        self.text.insert("end", message)
        self.text.see("end")  # autoscroll to end


def log(line):
    with open("log.txt", "a", errors="replace") as file:
        file.writelines([f"{datetime.now()} - {str(line)}\n"])


class UrlType(Enum):
    single = 1
    playlist = 2
    single_and_playlist = 3
    not_youtube = 4
    neither_single_nor_playlist = 5


if __name__ == "__main__":
    app = App()
    app.mainloop()
