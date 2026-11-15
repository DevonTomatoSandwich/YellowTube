import tkinter as tk


# Modal to decide if single/playlist
class AudioChoiceModal(tk.Toplevel):
    def __init__(self, app: tk.Tk, url, *args):
        tk.Toplevel.__init__(
            self, app, *args
        )  # todo easy why is app in the base constructor?
        self.app = app
        self.url = url
        self.title("Download Type")
        self.configure(background=app.background_color)

        # Window size
        width = 400
        height = 100
        self.minsize(width, height)
        # Window position
        main_width = app.winfo_width()
        main_height = app.winfo_height()
        center_x = app.winfo_x() + (main_width // 2) - (width // 2)
        center_y = app.winfo_y() + (main_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{center_x}+{center_y}")

        tk.Label(
            self,
            text="Url contains a single track and a playlist. \nWhich do you want to download?",
            width=width,
            wraplength=width,
            font=app.normalFont,
            bg=app.background_color,
        ).pack(pady="5")

        options_frame = tk.Frame(self, width=width, height=100, bg=app.background_color)
        options_frame.pack(fill=tk.BOTH, side=tk.TOP, padx=80)

        singleButton = tk.Button(
            options_frame,
            text="Single Track",
            command=self.handle_single_click,
            font=app.normalFont,
            bg=app.background_color,
        )
        singleButton.pack(side=tk.LEFT, expand=True)

        playlistButton = tk.Button(
            options_frame,
            text="Playlist",
            command=self.handle_playlist_click,
            font=app.normalFont,
            bg=app.background_color,
        )
        playlistButton.pack(side=tk.LEFT, expand=True)

        # Setting a grab is the usual way to make a dialog modal.
        # While the grab is in effect the user cannot interact with the other windows of the application.
        self.grab_set()

    def handle_single_click(self):
        self.destroy()
        self.update()  # todo easy why update? and below
        self.app.download_single(self.url)

    def handle_playlist_click(self):
        self.destroy()
        self.update()
        self.app.download_playlist(self.url)
