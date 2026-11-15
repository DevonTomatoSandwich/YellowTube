from tkinter import *
from PIL import Image, ImageTk


# todo easy acknowledge and tidy
class LoadingLabel(Label):
    def __init__(self, master, **config_args):
        self.config_args = config_args
        if not "width" in self.config_args or not "height" in self.config_args:
            raise ("LoadingLabel must have height and width!")
        seq = []
        with Image.open("loading_spinner.gif") as im:
            try:
                while 1:
                    seq.append(im.copy())
                    im.seek(len(seq))  # skip to next frame
            except EOFError:
                pass  # we're done
            # try:
            #     self.delay = im.info["duration"]
            # except KeyError:
            self.delay = 40
            first = seq[0].convert("RGBA")
            first = first.resize(
                (self.config_args["width"], self.config_args["height"]),
                Image.LANCZOS,
            )
            self.frames = [ImageTk.PhotoImage(first)]
            Label.__init__(self, master, image=self.frames[0])
            # temp = seq[0]
            for image in seq[1:]:
                # temp.paste(image)
                frame = image.convert("RGBA")
                frame = frame.resize(
                    (self.config_args["width"], self.config_args["height"]),
                    Image.LANCZOS,
                )
                self.frames.append(ImageTk.PhotoImage(frame))
            self.idx = 0
            # todo easy why have return type self.cancel?
            self.cancel = self.after(self.delay, self.play)

    def play(self):
        self.config(image=self.frames[self.idx], **self.config_args)
        self.idx += 1
        if self.idx == len(self.frames):
            self.idx = 0
        self.cancel = self.after(self.delay, self.play)
