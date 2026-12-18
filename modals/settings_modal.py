import tkinter as tk
from threading import Thread
import requests

from gif_label import GifLabel

GITHUB_REPO = "DevonTomatoSandwich/YellowTube"
# todo check working https://api.github.com/repos/DevonTomatoSandwich/YellowTube/releases/latest


# Modal to adjust settings
class SettingsModal(tk.Toplevel):
    def __init__(self, app: tk.Tk, current_version, *args):
        tk.Toplevel.__init__(self, *args)
        self.app = app
        self.current_version = current_version
        self.title("Settings")
        self.iconbitmap(app.get_resource_path("icon.ico"))
        self.configure(background=app.background_color)

        # Window size
        width = 400
        height = 200
        self.minsize(width, height)
        # Window position
        main_width = app.winfo_width()
        main_height = app.winfo_height()
        center_x = app.winfo_x() + (main_width // 2) - (width // 2)
        center_y = app.winfo_y() + (main_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{center_x}+{center_y}")

        # """
        # Each check for an update will have 2 separate buttons "Check for Update" and "Download & Install Update"
        # At first the download update button is hidden, when either button is clicked a request is made and spinner shows on right of button and button disabled
        # """

        gif_size = 30

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        # sep = tk.Separator(self, orient="vertical")

        # YellowTube label
        youtube_cell_left = tk.Frame(
            self,
            bg=self.app.background_color,
            highlightbackground="black",
            highlightthickness=1,
        )
        youtube_cell_left.grid(row=0, column=0, sticky=tk.NSEW)

        tk.Label(
            youtube_cell_left,
            text="YellowTube",
            font=self.app.normalFont,
            bg=self.app.background_color,
        ).pack(side=tk.RIGHT, padx=5)

        # YellowTube frame
        yellow_tube_frame = tk.Frame(
            self,
            highlightbackground="black",
            highlightthickness=1,
            # width=width,
            # height=200,
            bg=self.app.background_color,
        )
        yellow_tube_frame.grid(row=0, column=1, sticky=tk.NSEW)

        # Update frame
        # self.yellow_tube_inner_frame = tk.Frame(
        #     self,
        #     width=width,
        #     height=200,
        #     # bg=self.app.background_color
        # )
        # self.yellow_tube_inner_frame.pack(fill=tk.BOTH, side=tk.LEFT)

        # Current version Label
        tk.Label(
            yellow_tube_frame,
            text=f"Current Version: {self.current_version}",
            font=self.app.normalFont,
            bg=self.app.background_color,
        ).pack(side=tk.TOP)

        self.check_update_yellow_tube_button = tk.Button(
            yellow_tube_frame,
            text="Check for Update",
            command=self.check_for_update_yellow_tube_click,
            font=app.normalFont,
            bg=app.background_color,
        )
        self.check_update_yellow_tube_button.pack(side=tk.LEFT, padx=10)

        # Download button (Hidden initially)
        self.download_button = tk.Button(
            yellow_tube_frame,
            text="Download & Install Update",
            command=self.start_download,
            font=app.normalFont,
            bg=app.background_color,
        )

        # Loading gif frame (Hidden initially)
        self.gif_frame = tk.Frame(
            yellow_tube_frame,
            bg=self.app.background_color,
            width=gif_size,
            height=gif_size,
            padx=0,
        )
        self.gif_frame.pack(side=tk.RIGHT)
        self.gif = GifLabel(
            self.gif_frame,
            app.get_resource_path("loading.gif"),
            bg=self.app.background_color,
            width=gif_size,
            height=gif_size,
            padx=0,
        )

        # update_yt_dlp_button = tk.Button(
        #     self,
        #     text="Update yt-dlp",
        #     command=self.update_yt_dlp_click,
        #     font=self.app.normalFont,
        #     bg=self.app.background_color,
        # )
        # update_yt_dlp_button.pack(side=tk.TOP)

        # Setting a grab is the usual way to make a dialog modal.
        # While the grab is in effect the user cannot interact with the other windows of the application.
        self.grab_set()

    def check_for_update_yellow_tube_click(self):
        print("check_for_update_yellow_tube_click")

        # Update button state inc message and disable
        self.check_update_yellow_tube_button.configure(
            text="Checking for updates...", fg="white", state=tk.DISABLED
        )

        # Show loading spinner
        self.gif.start()
        self.gif.pack()

        # Run in a separate thread to prevent freezing the UI
        Thread(target=self.check_for_update_yellow_tube, daemon=True).start()

        # self.destroy()

    # todo tidy
    def check_for_update_yellow_tube(self):
        url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                latest_version = data.get("tag_name")

                if latest_version != self.current_version:
                    self.download_button.configure(
                        text=f"New version available: {latest_version}!",
                        # text_color="#00FF00",
                    )

                    # Get download URL and filename from release assets
                    assets = data.get("assets", [])
                    if assets:
                        self.download_url = assets[0].get("browser_download_url")
                        self.file_name = assets[0].get("name")

                        # Show download button and hide check button
                        self.check_update_yellow_tube_button.pack_forget()
                        # self.gif_frame.pack_forget()
                        self.download_button.pack(side=tk.LEFT)
                        # self.gif_frame.pack(side=tk.LEFT)
                    else:
                        self.check_update_yellow_tube_button.configure(
                            text="Update found but no asset data available",
                            state=tk.NORMAL,
                        )
                else:
                    self.check_update_yellow_tube_button.configure(
                        text="No updates. Check again?",
                        state=tk.NORMAL,
                    )
        except Exception as e:
            self.check_update_yellow_tube_button.configure(
                text="Failed to check for updates.", fg="red"
            )
        finally:
            # Hide loading spinner
            self.gif.stop()
            self.gif.pack_forget()

    def start_download(self):
        pass  # todo

    # def update_yt_dlp_click(self):
    #     print("update_yt_dlp_click")
    #     self.destroy()
