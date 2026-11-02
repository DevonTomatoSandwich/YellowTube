import tkinter as tk
import tkinter.font as tkFont
import url_methods as url_methods
from tkinter import filedialog as fd
from datetime import datetime
from threading import Thread
from loading_label import LoadingLabel
import sys
import queue
from yt_dlp import YoutubeDL

# from time import sleep

dummy_out_dir = r"C:\Users\Jack\Desktop\Music\TESTTODELETE"  # \timerz" #todo

root = tk.Tk()

# Setting some window properties
root.title("YellowTube Music Downloader :)")
background_color = "yellow2"  # for more https://cs111.wellesley.edu/archive/cs111_fall14/public_html/labs/lab12/tkintercolor.html
root.configure(background=background_color)

# Window size
width = 800
height = 400
root.minsize(width, height)
# Window position
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
center_x = (screen_width // 2) - (width // 2)
center_y = (screen_height // 2) - (height // 2)
root.geometry(f"{width}x{height}+{center_x}+{center_y}")

# Fonts
headingFont = tkFont.Font(family="Helvetica", size=16, weight=tkFont.BOLD, underline=1)
normalFont = tkFont.Font(family="Helvetica", size=12, weight=tkFont.NORMAL)
entryFont = tkFont.Font(family="Helvetica", size=10, weight=tkFont.NORMAL)


# Modal to decide if single/playlist
class Modal(tk.Toplevel):
    def __init__(self, master, url, *args):
        tk.Toplevel.__init__(self, master, *args)
        self.title("Download Type")
        self.configure(background=background_color)

        # Window size
        width = 400
        height = 100
        self.minsize(width, height)
        # Window position todo make it center of root
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        center_x = (screen_width // 2) - (width // 2)
        center_y = (screen_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{center_x}+{center_y}")

        tk.Message(
            self,
            text="Url contains a single track and a playlist. Which do you want to download?",
            width=width - 50,  # todo padding?
            font=normalFont,
            bg=background_color,
        ).pack()

        options_frame = tk.Frame(self, width=width, height=100, bg=background_color)
        options_frame.pack(fill=tk.BOTH, side=tk.TOP, padx=80)

        def handle_single_click():
            self.destroy()
            self.update()
            download_single(url)

        singleButton = tk.Button(
            options_frame,
            text="Single Track",
            command=handle_single_click,
            font=normalFont,
            bg=background_color,
        )
        singleButton.pack(side=tk.LEFT, expand=True)

        def handle_playlist_click():
            self.destroy()
            self.update()
            download_playlist(url)

        playlistButton = tk.Button(
            options_frame,
            text="Playlist",
            command=handle_playlist_click,
            font=normalFont,
            bg=background_color,
        )
        playlistButton.pack(side=tk.LEFT, expand=True)

        self.grab_set()  # todo whats this


###
# DOWNLOAD
###

# Youtube url

youtube_frame = tk.Frame(root, width=width, height=100, bg=background_color)
youtube_frame.pack(fill=tk.BOTH, side=tk.TOP)

# Youtube url label
youtubeLabel = tk.Label(
    youtube_frame, text="YouTube Url:", font=normalFont, bg=background_color
)
youtubeLabel.pack(side=tk.LEFT, anchor="w")

# Youtube url edit

entry_text = tk.StringVar()
youtubeEntry = tk.Entry(
    youtube_frame,
    width=200,
    font=entryFont,
    bg=background_color,
    textvariable=entry_text,
)
youtubeEntry.pack(side=tk.LEFT, anchor="w", padx=5)
entry_text.set("https://www.youtube.com/watch?v=ojFsmDqj9VI")


# todo make super class for these
class SingleThread(Thread):
    def __init__(self, _url, _output_dir, _output_queue):
        super().__init__()
        self.url = _url
        self.output_dir = _output_dir
        self.output_queue = _output_queue

    def run(self):

        # all info can be found in https://github.com/yt-dlp/yt-dlp/blob/master/yt_dlp/YoutubeDL.py#L230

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
            "outtmpl": {"default": f"{self.output_dir}/%(title)s.%(ext)s"},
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
        }

        # Disable the button to prevent multiple clicks
        downloadButton.config(state=tk.DISABLED)

        # Show loading spinner
        anim.grid(row=0, column=2, sticky=tk.EW)

        old_stdout = sys.stdout
        redirect = Redirect()
        sys.stdout = redirect

        self.output_queue.put(f"Started getting info for the single track\n")

        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([self.url])

        self.output_queue.put(f"file output to {self.output_dir}\n")
        self.output_queue.put(f"Finished !!!")

        sys.stdout = old_stdout
        # todo redirect errors?

        # Hide loading spinner
        anim.grid_forget()

        # Enable the button again
        downloadButton.config(state=tk.NORMAL)


class PlaylistThread(Thread):
    def __init__(self, _url, _output_dir, _output_queue):
        super().__init__()
        self.url = _url
        self.output_dir = _output_dir
        self.output_queue = _output_queue

    def run(self):
        pass  # todo


def add_with_highlight(line, first_word):
    start_pos = f"{line_number}.0"
    log(start_pos)
    end_pos = f"{line_number}.{len(first_word)}"
    log(end_pos)
    text.insert("end", f"{line}")
    text.tag_add(first_word, start_pos, end_pos)


def get_tag_from_first_word(first_word):
    if first_word in highlights:
        return first_word
    return None


# todo sort
line_number = 0


def addLine(line):
    global line_number
    line_number += 1
    log(f"processing '{line.rstrip()}' {line_number}")

    first_word = line.split(" ")[0]
    highlight_tag = get_tag_from_first_word(first_word)
    if highlight_tag is not None:
        add_with_highlight(line, first_word)
        return
    text.insert("end", f"{line}")


def process_queue():
    try:
        line = output_queue.get_nowait()
        addLine(line)
        # text.insert("end", line)
        # text.see("end")  # autoscroll
    except queue.Empty:
        if not myThread.is_alive():
            return  # stop further processing of the queue
    root.after(100, process_queue)


def download_playlist(url):
    global myThread, output_queue, line_number

    # output_dir = fd.askdirectory(title="Select the directory to download the playlist")
    # todo what if cancel

    # Clear text output
    text.delete(1.0, tk.END)
    line_number = 0

    output_queue = queue.Queue()  # todo read more on queue, should i destroy when done?
    myThread = PlaylistThread(url, dummy_out_dir, output_queue)
    myThread.start()
    process_queue()


def download_single(url):
    global myThread, output_queue, line_number

    # output_dir = fd.askdirectory(title="Select the directory to download the single")
    # todo what if cancel

    # Clear text output
    text.delete(1.0, tk.END)
    line_number = 0

    output_queue = queue.Queue()  # todo read more on queue, should i destroy when done?
    myThread = SingleThread(url, dummy_out_dir, output_queue)
    myThread.start()
    process_queue()


def on_download_click():
    log("on_download_click")

    url = youtubeEntry.get()
    # todo enum
    match url_methods.type(url):
        case "single":
            download_single(url)
        case "playlist":
            download_playlist(url)
        case "single_and_playlist":
            log("single track and playlist were detected")

            modal = Modal(root, url)
            log("after modal")
            root.wait_window(modal)
            log("after wait")
        case "not youtube":
            append_to_text(
                "Error: Url was not detected as youtube, needs to contain 'www.youtube.com/'"
            )
        case "no track or playlist detected":
            append_to_text(
                "Error: Url could not detect a track or playlist. "
                "Tracks must have '/watch?v=', playlists must have either '/playlist?list=' or '&list='"
            )
        case _:
            append_to_text(f"Url type not accounted for {url_methods.type(url)}")


class Redirect:
    def __init__(self):
        pass

    def write(self, message):
        output_queue.put(message)

    def flush(self):
        pass


def append_to_text(message):
    text.insert("end", message)
    text.see("end")  # autoscroll to end


# Download frame (including spinner)

download_grid_frame = tk.Frame(root, width=250, height=40, bg=background_color)
download_grid_frame.pack()
download_grid_frame.grid_columnconfigure(0, uniform=1)
download_grid_frame.grid_columnconfigure(1, uniform=3)
download_grid_frame.grid_columnconfigure(2, uniform=1)

# Download button

downloadButton = tk.Button(
    download_grid_frame,
    text="Download",
    command=on_download_click,
    font=normalFont,
    bg=background_color,
)
downloadButton.grid(row=0, column=1, sticky=tk.NSEW)

# Spinner todo rename anim
anim = LoadingLabel(download_grid_frame, width=30, height=30, bg=background_color)


# Output Frame (with Text and Scrollbar)

frame = tk.Frame(root, bg=background_color)
frame.pack(expand=True, fill="both")

text = tk.Text(frame, bg=background_color)
# Map for lines that start with a prefix to the highlight color
highlights = {
    "[youtube]": "orange",
    "[youtube:tab]": "orange",
    "[info]": "grey",
    "[download]": "CadetBlue1",
    "[ExtractAudio]": "DarkOrchid1",  # light purple
    "Finished": "green",
}
for tag, background in highlights.items():
    text.tag_configure(tag, background=background, foreground="black")
text.pack(side="left", fill="both", expand=True)

scrollbar = tk.Scrollbar(frame, bg=background_color)
scrollbar.pack(side="right", fill="y")

text["yscrollcommand"] = scrollbar.set
scrollbar["command"] = text.yview


def log(line):
    with open("log.txt", "a", errors="replace") as file:
        file.writelines([f"{datetime.now()} - {str(line)}\n"])


root.mainloop()
