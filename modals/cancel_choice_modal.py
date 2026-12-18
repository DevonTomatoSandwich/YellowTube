import tkinter as tk
import ctypes


# Modal to decide if cancel download and quit or wait
class CancelChoiceModal(tk.Toplevel):
    def __init__(self, app: tk.Tk, *args):
        tk.Toplevel.__init__(self, *args)
        self.app = app
        self.title("Quit ?")
        self.iconbitmap(app.get_resource_path("icon.ico"))
        self.configure(background=app.background_color)

        # Window size
        width = 250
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
            text="A download is in progress",
            width=width,
            wraplength=width,
            font=app.normalFont,
            bg=app.background_color,
        ).pack(pady="5")

        options_frame = tk.Frame(self, width=width, height=100, bg=app.background_color)
        options_frame.pack(fill=tk.BOTH, side=tk.TOP, padx=40)

        waitButton = tk.Button(
            options_frame,
            text="Wait",
            command=self.handle_wait_click,
            font=app.normalFont,
            bg=app.background_color,
        )
        waitButton.pack(side=tk.LEFT, expand=True)

        quitButton = tk.Button(
            options_frame,
            text="Quit",
            command=self.handle_quit_click,
            font=app.normalFont,
            bg=app.background_color,
        )
        quitButton.pack(side=tk.LEFT, expand=True)

        # Setting a grab is the usual way to make a dialog modal.
        # While the grab is in effect the user cannot interact with the other windows of the application.
        self.grab_set()

    def handle_wait_click(self):
        self.destroy()

    def handle_quit_click(self):
        self.app.log("User chose to quit app")

        # Close this modal
        self.destroy()

        # Stop the download thread
        # Raise SystemExit exception in the download thread.
        # This is equivalent to ctrl-c in the terminal, so it is safer than killing the thread
        ctypes.pythonapi.PyThreadState_SetAsyncExc(
            ctypes.c_long(self.app.thread.ident), ctypes.py_object(SystemExit)
        )

        # Quit the app
        self.app.destroy()
