import os
import sys
import tkinter as tk
from tkinter import filedialog as fd
import tkinter.font as tkFont
from datetime import datetime
from enum import Enum
import queue
from PIL import Image, ImageTk

# Custom
from download_thread import DownloadThread, AudioType
from modals.audio_choice_modal import AudioChoiceModal
from modals.cancel_choice_modal import CancelChoiceModal
from modals.settings_modal import SettingsModal
from gif_label import GifLabel

# todo medium open output folder when done
# todo last sort imports and methods in all files
# todo disable cursor and typing in the output window

# Note when making a release refer to this number
CURRENT_VERSION = "v1.0.0"


# todo easy window appears starting in top left when opening
class App(tk.Tk):

    def __init__(self, unit_test=None):
        super().__init__()

        # Unit Testing
        self.unit_test = unit_test

        # Threading
        # Note: Needed in case we close the app with no thread started
        self.thread = None

        # Fonts
        self.normalFont = tkFont.Font(family="Helvetica", size=12, weight=tkFont.NORMAL)

        # Setting window properties
        self.title("YellowTube")
        self.iconbitmap(self.get_resource_path("icon.ico"))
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
        tk.Label(
            youtube_frame,
            text="YouTube Url:",
            font=self.normalFont,
            bg=self.background_color,
        ).pack(side=tk.LEFT)

        # Youtube url edit
        self.entry_text = tk.StringVar()
        youtube_entry = tk.Entry(
            youtube_frame,
            font=tkFont.Font(family="Helvetica", size=10, weight=tkFont.NORMAL),
            bg=self.background_color,
            textvariable=self.entry_text,
        )
        youtube_entry.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        # Set the keyboard focus to the entry when app starts
        youtube_entry.focus()
        self.entry_text.set("")
        #     "https://www.youtube.com/watch?v=3ZNLxu1RHXc"
        # )  # todo last remove when not setting the url before starting

        # Download frame (including spinner)
        download_height = 30
        download_frame = tk.Frame(
            self, height=download_height, bg=self.background_color
        )
        download_frame.pack(fill="x")

        # Spacer frame
        frame_empty_left = tk.Frame(download_frame, bg=self.background_color, padx=0)
        frame_empty_left.pack(fill="x", expand=True, side="left")
        # Add equivalent of 3 button widths into the frame
        tk.Frame(
            frame_empty_left,
            bg=self.background_color,
            width=(download_height * 3),
            height=download_height,
            padx=0,
        ).pack(side="left", fill="y")

        # Download button
        self.download_button = tk.Button(
            download_frame,
            text="Download",
            command=self.on_download_click,
            font=self.normalFont,
            bg=self.background_color,
        )
        self.download_button.pack(side="left", fill="y")
        # Bind 'Enter' key to same function as download button
        self.bind("<Return>", lambda _: self.on_download_click())

        # Options frame
        options_frame = tk.Frame(download_frame, bg=self.background_color)
        options_frame.pack(fill="x", expand=True, side="right")

        # Loading gif frame
        self.gif_frame = tk.Frame(
            options_frame,
            bg=self.background_color,
            width=download_height,
            height=download_height,
            padx=0,
        )
        self.gif_frame.pack(fill="both", side="left")
        self.gif = GifLabel(
            self.gif_frame,
            self.get_resource_path("loading.gif"),
            bg=self.background_color,
            width=download_height,
            height=download_height,
            padx=0,
        )

        # Settings
        settings_image = Image.open(self.get_resource_path("settings.png"))
        settings_image = settings_image.convert("RGBA").resize(
            (download_height, download_height)
        )
        setting_photo_image = ImageTk.PhotoImage(settings_image)
        self.settings_button = tk.Button(
            options_frame,
            image=setting_photo_image,
            bg=self.background_color,
            command=self.on_settings_click,
            padx=0,
            pady=0,
        )
        self.settings_button.image = setting_photo_image
        self.settings_button.pack(side="right", fill="both")

        # About
        about_photo_image = Image.open(self.get_resource_path("about.png"))
        about_image = about_photo_image.convert("RGBA").resize(
            (download_height, download_height)
        )
        about_photo_image = ImageTk.PhotoImage(about_image)
        self.about_button = tk.Button(
            options_frame,
            image=about_photo_image,
            bg=self.background_color,
            command=self.on_about_click,
            padx=0,
            pady=0,
        )
        self.about_button.image = about_photo_image
        self.about_button.pack(side="right", fill="both")

        # Output Frame (with Text and Scrollbar)
        output_frame = tk.Frame(self, bg=self.background_color)
        output_frame.pack(expand=True, fill="both")

        # Output Text
        self.text = tk.Text(output_frame, bg=self.background_color)
        # Map for lines that start with a prefix to the highlight color
        self.highlights = {
            "[youtube]": "orange",
            "[youtube:tab]": "orange",
            "[info]": "grey",
            "[download]": "CadetBlue1",
            "[ExtractAudio]": "DarkOrchid1",  # Light purple
            "Finished": "green",
            "ERROR:": "red",
            "WARNING:": "red3",  # Duller red
        }
        for tag, background in self.highlights.items():
            self.text.tag_configure(tag, background=background, foreground="black")
        self.text.pack(side="left", fill="both", expand=True)

        # Initialize the line number
        # Note: Initialization needed here in case not downloading
        self.line_number = 1

        # Output Scrollbar
        scrollbar = tk.Scrollbar(output_frame, bg=self.background_color)
        scrollbar.pack(side="right", fill="y")
        self.text["yscrollcommand"] = scrollbar.set
        scrollbar["command"] = self.text.yview

        # Override the close action
        self.protocol("WM_DELETE_WINDOW", self.before_close)

    def highlight_first_word(self, line):
        """Add a highlight to this line for the first word if the first
           word is in self.highlights

        :param str line: All text in the line
        """

        first_word = line.split(" ")[0]
        if first_word not in self.highlights:
            return

        start_pos = f"{self.line_number}.0"
        end_pos = f"{self.line_number}.{len(first_word)}"
        self.text.tag_add(first_word, start_pos, end_pos)

    def addLine(self, line: str):
        """Takes the line and adds it to the text output. Handles carriage return.

        :param str line: The line taken from the queue i.e. the stdout, before any formatting
        """
        self.log(line)
        if len(line) > 0 and line[0] == "\r":
            self.log("Carriage detected!")
            # Carriage detected! this can happen for lines showing download progress
            # Remove the carriage if at the front
            line = line.lstrip()
            # Delete everything on the current line
            self.text.delete("end-1c linestart", "end-1c lineend")
            # Then add the line as usual
            self.append_to_text(line)
            self.highlight_first_word(line)
            # Note: Do not increase the line number
        else:
            # No carriage detected
            self.append_to_text(line)
            self.highlight_first_word(line)
            # Increase the line number depending if there are new lines in the 'line'.
            # This can happen if errors are printed to the output text with new lines starting with 'at' to point to places in code
            self.log(f"line.count(\"\n\") = {line.count("\n")}")
            self.line_number += line.count("\n")

    def process_queue(self):
        """Will try to get a lines from the queue (populated by stdout and stderr)
        and add it to the output text. Calls itself recursively until the thread is
        finished and the queue is empty
        """
        try:
            # Note: get_nowait() is preferred over get() as get_nowait will throw if empty. Also get waits for an item
            line = self.output_queue.get_nowait()
            self.addLine(line)

            # Add a line if there is a privacy issue for further help
            possible_privacy_phrases = [
                "Unable to recognize playlist. Downloading just video",  # Possible if private playlist where the public video is in the url
                "[youtube:tab] YouTube said: The playlist does not exist.",  # For private playlist
            ]
            if any(phrase in line for phrase in possible_privacy_phrases):
                self.addLine(
                    "WARNING: Possibly the playlist is private. If so and you own the playlist, try making it public\n"
                )
            elif "Private video. If the owner of this video has granted" in line:
                # For private single
                self.addLine(
                    "WARNING: Possibly the video is private. If so and you own the video, try making it public\n"
                )

            # Immediately process the queue again if it it not empty
            if not self.output_queue.empty():
                self.process_queue()
        except queue.Empty:
            if not self.thread.is_alive():
                return  # Stop further processing of the queue
        self.after(100, self.process_queue)

    def download(self, url, audio_type):
        """Starts a new thread to download the mp3(s) given the url and
        whether single or playlist. Starts a queue to listen to any stdout
        produced by te thread.

        :param str url: The youtube url
        :param AudioType audio_type: Download as a single or playlist
        """
        if self.unit_test is not None:
            output_dir = self.unit_test["output_dir"]
        else:
            output_dir = fd.askdirectory(
                title=f"Select the directory to download the {audio_type.name}"
            )
        if output_dir == "":
            return  # The file dialog was cancelled

        # Clear text output
        self.text.delete(1.0, tk.END)
        self.line_number = 1

        self.output_queue = (
            queue.Queue()
        )  # todo medium read more on queue, consider Queue.shutdown if app closed also quit  thread somehow
        self.thread = DownloadThread(self, url, output_dir, audio_type)
        self.thread.start()
        self.process_queue()

    def download_single(self, url):
        self.download(url, AudioType.single)

    def download_playlist(self, url):
        self.download(url, AudioType.playlist)

    def append_to_text(self, line):
        """Appends a line to the end of the output text

        :param str line: The line to append
        """
        self.text.insert("end-1c", line)
        self.text.see("end")  # Autoscroll to end

    def on_download_click(self):
        url = self.entry_text.get()
        url_type = self.get_url_type(url)
        self.log(url_type)
        match url_type:
            case UrlType.single:
                self.download_single(url)
            case UrlType.playlist:
                self.download_playlist(url)
            case UrlType.single_and_playlist:
                if self.unit_test is not None:
                    if self.unit_test["is_single"]:
                        self.download_single(url)
                    else:
                        self.download_playlist(url)
                else:
                    modal = AudioChoiceModal(self, url)
                    self.wait_window(modal)
            case UrlType.not_youtube:
                self.addLine(
                    "ERROR: Url was not detected as youtube, needs to contain 'www.youtube.com/'"
                )
            case UrlType.neither_single_nor_playlist:
                self.addLine(
                    "ERROR: Url could not detect a track or playlist. "
                    "Tracks must have '/watch?v=', playlists must have either '/playlist?list=' or '&list='"
                )
            case _:
                self.addLine(f"ERROR: Url type '{url_type}' not accounted for")

    def on_settings_click(self):

        print("on_settings_click")
        modal = SettingsModal(self, CURRENT_VERSION)
        # todo do you need wait_window if there is a grab_set in SettingsModal constructor?
        self.wait_window(modal)

    def on_about_click(self):
        print("on_about_click")

    def get_url_type(self, url):
        """Gets the url type to help with what to download / display to the user

        :param str url: The youtube url
        :return UrlType: Type to help with what to download / display to the user
        """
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
            return UrlType.neither_single_nor_playlist

    def before_close(self):
        if self.thread is not None and self.thread.is_alive():
            # Something is still downloading, ask the user if they want to quit
            CancelChoiceModal(self)
        else:
            self.destroy()

    def get_resource_path(self, file_name_and_ext):
        if hasattr(sys, "_MEIPASS"):
            # See the app.spec file which points temp resources to the Temp\_MEI...\YellowTube\resources folder
            return os.path.join(
                sys._MEIPASS, "YellowTube", "resources", file_name_and_ext
            )
        # In development case there is no _MEIPASS property
        return os.path.join(os.path.abspath("."), "resources", file_name_and_ext)

    # todo clear log if starting for first time on new day, maybe put the day in the log file name so you know
    # doesnt have to be starting the app can be first write to log on a new day, if no file exists remove all log files befroe doing the log
    def log(self, message):
        """Appends logs to a text file since stdout is redirected and print can be messy

        :param str line: Any message
        """
        with open("log.txt", "a", errors="replace") as file:
            file.writelines([f"{datetime.now()} - {str(message)}\n"])


class UrlType(Enum):
    single = 1
    playlist = 2
    single_and_playlist = 3
    not_youtube = 4
    neither_single_nor_playlist = 5


if __name__ == "__main__":
    app = App()
    app.mainloop()
