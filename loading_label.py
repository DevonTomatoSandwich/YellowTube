from tkinter import Label
from PIL import Image
from PIL.ImageTk import PhotoImage


# todo easy rename modules with better casing in a later commit

class GifLabel(Label):
    """
    Originally taken from https://blog.pythonlibrary.org/2023/12/05/viewing-an-animated-gif-with-python/
    by "Mike"
    Code changes include:
     - MODIFY import less
     - MODIFY better class name
     - ADD config args so that any normal label properties can be set e.g. width/height/background
     - MODIFY use super().__init__ then image is set later instead of calling Label.__init__
     - MODIFY open gif file using a with block for disposal
     - MODIFY width/height/background taken from config_args else image else fallback
     - MODIFY building frames: relies on number of frames rather than throwing EOF
     - MODIFY building frames: does not need extra sequence class var
     - MODIFY building frames: seeks next image with index instead of re-calculating length
     - MODIFY building frames: does the copy, convert and resize in one place rather than initially too
     - MODIFY add resize method for each frame
     - MODIFY cancel id removed as not used with after_cancel
     - ADD start/stop methods as play was ALWAYS running even when unpacked
     - MODIFY play function name to draw as more appropriate 

    """

    def __init__(self, master, file_name_and_ext, **config_args):
        super().__init__(master, **config_args)

        with Image.open(file_name_and_ext) as gif_image_file:
            # Set properties using image if necessary
            # Width
            if "width" in config_args:
                width = config_args["width"]
            else:
                width = gif_image_file.width
            # Height
            if "height" in config_args:
                height = config_args["height"]
            else:
                height = gif_image_file.height
            # Delay (time between each frame)
            if "delay" in config_args:
                self.delay = config_args["delay"]
            elif "duration" in gif_image_file.info:
                self.delay = gif_image_file.info["duration"]
            else:
                self.delay = 40  # Fallback if gif has no duration

            # Build frames
            self.frames = []
            for i in range(gif_image_file.n_frames):
                gif_image_file.seek(i)
                image = (
                    gif_image_file.copy()
                    .convert("RGBA")
                    .resize((width, height), Image.LANCZOS)
                )
                self.frames.append(PhotoImage(image))

    def start(self):
        self.index = 0
        self.is_stopped = False
        self.draw()

    def stop(self):
        self.is_stopped = True

    def draw(self):
        # Stop drawing if stopped
        if self.is_stopped:
            return

        # Set the new frame
        self.config(image=self.frames[self.index])

        # Get the next index
        self.index += 1
        if self.index == len(self.frames):
            self.index = 0

        # Re-draw after delay
        self.after(self.delay, self.draw)
