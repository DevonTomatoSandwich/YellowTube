import tkinter as tk
from tkinter import ttk
import tkinter.font as tkFont
import url_methods as url_methods
import single_track
import playlist
from tkinter import filedialog as fd
from datetime import datetime
from threading import Thread
from loading_label import LoadingLabel
import sys

dummy_out_dir = r"C:\Users\Jack\Desktop\Music\TESTTODELETE"  # \timerz"

# from time import sleep

root = tk.Tk()

# Setting some window properties
root.title("Yellow Tube Music Downloader :)")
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

# Common properties
headingFont = tkFont.Font(family="Helvetica", size=16, weight=tkFont.BOLD, underline=1)
normalFont = tkFont.Font(family="Helvetica", size=12, weight=tkFont.NORMAL)
entryFont = tkFont.Font(family="Helvetica", size=10, weight=tkFont.NORMAL)


# Modal for single/playlist
class Modal(tk.Toplevel):
    def __init__(self, master, url, *args):
        tk.Toplevel.__init__(self, master, *args)
        self.title("Download Type")
        self.configure(background=background_color)
        self.output = ""

        # Window size
        width = 400
        height = 100
        self.minsize(width, height)
        # Window position
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        center_x = (screen_width // 2) - (width // 2)
        center_y = (screen_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{center_x}+{center_y}")

        tk.Message(
            self,
            text="Url detected a single track and playlist. Which do you want to download?",
            width=width - 50,
            font=normalFont,
            bg=background_color,
        ).pack()

        options_frame = tk.Frame(self, width=width, height=100, bg=background_color)
        options_frame.pack(fill=tk.BOTH, side=tk.TOP, padx=80)

        def on_single_click():
            log("Single track was chosen")
            # _url = j_url.reform_url_as_track(url)
            # output_dir = fd.askdirectory(
            #     title="Select the directory to download the track"
            # )

            # Clear text output
            text.delete(1.0, tk.END)

            # Show the progress bar
            show_progress_bar()

            thread = SingleThread(url, dummy_out_dir)  # todo output_dir
            thread.start()
            monitor(thread)
            self.output = thread.output
            # self.output = single_track.download(
            #     url,
            #     dummy_out_dir,  # output_dir,
            #     self.download_hook,
            # )

        singleButton = tk.Button(
            options_frame,
            text="Single Track",
            command=on_single_click,
            font=normalFont,
            bg=background_color,
        )
        singleButton.pack(side=tk.LEFT, expand=True)

        def on_playlist_click():
            log("Playlist was chosen")
            # _url = j_url.reform_url_as_playlist(url)
            # output_dir = fd.askdirectory(
            #     title="Select the directory to download the playlist"
            # )

            # Clear text output
            text.delete(1.0, tk.END)

            # Show the progress bar
            show_progress_bar()

            thread = PlaylistThread(url, dummy_out_dir)  # todo output_dir
            thread.start()
            monitor(thread)
            self.output = thread.output

        playlistButton = tk.Button(
            options_frame,
            text="Playlist",
            command=on_playlist_click,
            font=normalFont,
            bg=background_color,
        )
        playlistButton.pack(side=tk.LEFT, expand=True)

        self.grab_set()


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

# Download button


# todo make super class for these
class SingleThread(Thread):
    def __init__(self, _url, _output_dir):
        super().__init__()
        self.url = _url
        self.output_dir = _output_dir
        self.percent = 0
        self.count = 0  # todo for debugging
        self.output = ""
        self.first = True

    def run(self):
        self.output = single_track.download(
            self.url,
            self.output_dir,
            self.download_hook,
        )

    def download_hook(self, d):
        if d["status"] == "finished" or d["status"] == "downloading":
            print(f"bytes={d["downloaded_bytes"]}/{d["total_bytes"]}")

        if d["status"] == "finished":
            print("Done downloading, now post-processing ...")

        if d["status"] == "error":
            print("An error was detected, error info: <<<<<<<<<")
            print(d["info_dict"])
            print(">>>>>>>>> end error info")

        self.percent = (int)(100 * d["downloaded_bytes"] / d["total_bytes"])
        print(f"self.percent = '{self.percent}'")


class PlaylistThread(Thread):
    def __init__(self, _url, _output_dir):
        super().__init__()
        self.url = _url
        self.output_dir = _output_dir
        self.percent = 0
        self.count = 0  # todo for debugging
        self.output = ""
        self.first = True

    def run(self):
        self.output = playlist.download(
            self.url,
            self.output_dir,
            self.download_hook,
        )

    def download_hook(self, d):
        if d["status"] == "finished" or d["status"] == "downloading":
            print(f"bytes={d["downloaded_bytes"]}/{d["total_bytes"]}")

        if d["status"] == "finished":
            print("Done downloading, now post-processing ...")

        if d["status"] == "error":
            print("An error was detected, error info: <<<<<<<<<")
            print(d["info_dict"])
            print(">>>>>>>>> end error info")

        self.percent = (int)(100 * d["downloaded_bytes"] / d["total_bytes"])
        print(f"self.percent = '{self.percent}'")


# todo this is so reliant on thread that it should go in base class of single/playlist downloader threads
def monitor(thread):
    thread.count += 1
    if thread.is_alive():
        progress_bar["value"] = thread.percent
        if thread.percent > 1 and thread.first:
            # todo remove
            print("******************** count3 ********************")
            print(sys.stdout.output)
            print("******************** count3 ********************")
            thread.first = False
        root.after(100, lambda: monitor(thread))
    else:
        text.insert("end", thread.output)
        text.see("end")  # autoscroll to end

        # Enable the button again
        downloadButton.config(state=tk.NORMAL)

        # Hide progress bar
        progress_bar.grid_forget()
        progress_grid_frame.configure(height=0)  # Collapse frame for progress bar

        # Hide loading spinner
        anim.grid_forget()


def show_progress_bar():
    progress_bar.grid(row=0, column=0, sticky=tk.EW)
    anim.grid(row=0, column=2, sticky=tk.EW)


def on_download_click():
    url = youtubeEntry.get()

    match url_methods.type(url):
        case "single":
            # output_dir = fd.askdirectory(
            #     title="Select the directory to download the playlist"
            # )

            # Clear text output
            text.delete(1.0, tk.END)

            # Show the progress bar
            show_progress_bar()

            thread = SingleThread(url, dummy_out_dir)
            thread.start()
            monitor(thread)
            return thread.output

            # return single_track.download(
            #     url,
            #     r"C:\Users\Jack\Desktop\Music\TESTTODELETE",  # output_dir,
            #     self.download_hook,
            # )
        case "playlist":
            # output_dir = fd.askdirectory(
            #     title="Select the directory to download the playlist"
            # )

            # Clear text output
            text.delete(1.0, tk.END)

            # Show the progress bar
            show_progress_bar()

            thread = PlaylistThread(url, dummy_out_dir)
            thread.start()
            monitor(thread)
            return thread.output

            # return playlist.download(
            #     url,
            #     r"C:\Users\Jack\Desktop\Music\TESTTODELETE\playlist",  # output_dir,
            #     self.download_hook,
            # )
            # playlist.download(url, output_dir)
            # return ""
        case "single_and_playlist":
            log("single track and playlist were detected")

            modal = Modal(root, url)
            log("after modal")
            root.wait_window(modal)
            log("after wait")
            return modal.output
        case "not youtube":
            return "Error: Url was not detected as youtube, needs to contain 'www.youtube.com/'"
        case "no track or playlist detected":
            return "Error: Url could not detect a track or playlist. Tracks must have '/watch?v=' playlists must have either '/playlist?list=' or '&list='"
        case _:
            return f"Url type not accounted for {url_methods.type(url)}"


def handle_click():
    # Disable the button to prevent multiple clicks
    downloadButton.config(state=tk.DISABLED)

    on_download_click()
    # thread = CustomThread()
    # thread.start()
    # monitor(thread)


download_grid_frame = tk.Frame(root, width=250, height=40, bg=background_color)
download_grid_frame.pack()
download_grid_frame.grid_columnconfigure(0, uniform=1)
download_grid_frame.grid_columnconfigure(1, uniform=3)
download_grid_frame.grid_columnconfigure(2, uniform=1)


downloadButton = tk.Button(
    download_grid_frame,
    text="Download",
    command=handle_click,
    # command=on_download_click,
    font=normalFont,
    bg=background_color,
)
downloadButton.grid(row=0, column=1, sticky=tk.NSEW)

anim = LoadingLabel(download_grid_frame, width=30, height=30, bg=background_color)


# - Frame with Text and Scrollbar -

# Create a progress bar
progress_grid_frame = tk.Frame(root, bg=background_color, width=width)
progress_grid_frame.pack(fill="x")
progress_grid_frame.grid_columnconfigure(0, weight=1)

progress_bar = ttk.Progressbar(progress_grid_frame, mode="determinate")

frame = tk.Frame(root, bg=background_color)
frame.pack(expand=True, fill="both")

text = tk.Text(frame, bg=background_color)
text.pack(side="left", fill="both", expand=True)

scrollbar = tk.Scrollbar(frame, bg=background_color)
scrollbar.pack(side="right", fill="y")

text["yscrollcommand"] = scrollbar.set
scrollbar["command"] = text.yview


def log(message):
    print(f"{datetime.now()} {message}")
    # text.insert("end", message + "\n")
    # text.see("end")  # autoscroll


# old_stdout = sys.stdout
# redirect = Redirect(text)
# sys.stdout = redirect

root.mainloop()

# sys.stdout = old_stdout
