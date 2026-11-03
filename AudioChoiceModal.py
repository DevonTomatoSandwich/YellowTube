import tkinter as tk


# Modal to decide if single/playlist
class AudioChoiceModal(tk.Toplevel):
    def __init__(self, app, url, *args):
        tk.Toplevel.__init__(self, app, *args)
        self.title("Download Type")
        self.configure(background=app.background_color)

        # Window size
        width = 400
        height = 100
        self.minsize(width, height)
        # Window position todo make it center of root
        screen_width = app.winfo_screenwidth()
        screen_height = app.winfo_screenheight()
        center_x = (screen_width // 2) - (width // 2)
        center_y = (screen_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{center_x}+{center_y}")

        tk.Message(
            self,
            text="Url contains a single track and a playlist. Which do you want to download?",
            width=width - 50,  # todo padding?
            font=app.normalFont,
            bg=app.background_color,
        ).pack()

        options_frame = tk.Frame(self, width=width, height=100, bg=app.background_color)
        options_frame.pack(fill=tk.BOTH, side=tk.TOP, padx=80)

        def handle_single_click():
            self.destroy()
            self.update()
            app.download_single(url)

        singleButton = tk.Button(
            options_frame,
            text="Single Track",
            command=handle_single_click,
            font=app.normalFont,
            bg=app.background_color,
        )
        singleButton.pack(side=tk.LEFT, expand=True)

        def handle_playlist_click():
            self.destroy()
            self.update()
            app.download_playlist(url)

        playlistButton = tk.Button(
            options_frame,
            text="Playlist",
            command=handle_playlist_click,
            font=app.normalFont,
            bg=app.background_color,
        )
        playlistButton.pack(side=tk.LEFT, expand=True)

        self.grab_set()  # todo whats this
