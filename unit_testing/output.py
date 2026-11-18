# import pytest
import sys
import os

# from threading import Thread
import tkinter as tk

# import queue
import datetime

# todo medium tidy docstring info below and add to readme how to unit test and why. should we keep pytest.toml
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import App

"""
To be run from the root directory of this repo like:

$ pytest -s unit_testing/output.py 

note -s is for logging the print statements

"""

output_folder_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def test_01_not_youtube():
    common_test("www.google.com", "01_not_youtube.txt", is_downloading=False)


def test_02_not_single_or_playlist():
    common_test(
        "www.youtube.com/x", "02_not_single_or_playlist.txt", is_downloading=False
    )


def test_03_single_only():
    """
    Downloads the audio for video titled "3 SECOND TIMER ⏲️"
    """
    common_test(
        "https://www.youtube.com/watch?v=ojFsmDqj9VI",
        "03_single_only.txt",
        replace_in_output={
            "<<<file_path_webm>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.webm"
            ),
            "<<<file_path_mp3>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.mp3"
            ),
        },
        unit_test={"output_dir": output_folder_path},
    )


def test_04_playlist_only():
    """
    Downloads 2 single audio tracks from the playlist "YellowTube all public"
    Contains 2 videos
        - 3 SECOND TIMER ⏲️
        - 3 Second Countdown Timer With Sound Effect
    """
    common_test(
        "https://www.youtube.com/playlist?list=PLOg2MGjfKpDU",
        "04_playlist_only.txt",
        replace_in_output={
            "<<<file_path_webp1>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.webp"
            ),
            "<<<file_path_webm1>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.webm"
            ),
            "<<<file_path_mp31>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.mp3"
            ),
            "<<<file_path_webp2>>>": os.path.join(
                output_folder_path, "3 Second Countdown Timer With Sound Effect.webp"
            ),
            "<<<file_path_webm2>>>": os.path.join(
                output_folder_path, "3 Second Countdown Timer With Sound Effect.webm"
            ),
            "<<<file_path_mp32>>>": os.path.join(
                output_folder_path, "3 Second Countdown Timer With Sound Effect.mp3"
            ),
        },
        unit_test={"output_dir": output_folder_path},
    )


def test_05_both_choose_single():
    """
    Url contains a single and a playlist, choose single.
    From the playlist "YellowTube all public" the link is copied from the first video
    which contains video with title "3 SECOND TIMER ⏲️"
    """
    common_test(
        "https://www.youtube.com/watch?v=ojFsmDqj9VI&list=PLOg2MGjfKpDU&index=1",
        "05_both_choose_single.txt",
        replace_in_output={
            "<<<file_path_webm>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.webm"
            ),
            "<<<file_path_mp3>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.mp3"
            ),
        },
        unit_test={"output_dir": output_folder_path, "is_single": True},
    )


def test_06_both_choose_playlist():
    """
    Url contains a single and a playlist, choose playlist.
    From the playlist "YellowTube all public" the link is copied from the first video
    which contains video with title "3 SECOND TIMER ⏲️" (same as previous test)
    """
    common_test(
        "https://www.youtube.com/watch?v=ojFsmDqj9VI&list=PLOg2MGjfKpDU&index=1",
        "06_both_choose_playlist.txt",
        replace_in_output={
            "<<<file_path_webp1>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.webp"
            ),
            "<<<file_path_webm1>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.webm"
            ),
            "<<<file_path_mp31>>>": os.path.join(
                output_folder_path, "3 SECOND TIMER ⏲️.mp3"
            ),
            "<<<file_path_webp2>>>": os.path.join(
                output_folder_path, "3 Second Countdown Timer With Sound Effect.webp"
            ),
            "<<<file_path_webm2>>>": os.path.join(
                output_folder_path, "3 Second Countdown Timer With Sound Effect.webm"
            ),
            "<<<file_path_mp32>>>": os.path.join(
                output_folder_path, "3 Second Countdown Timer With Sound Effect.mp3"
            ),
        },
        unit_test={"output_dir": output_folder_path, "is_single": False},
    )


def test_07_private_single():
    """
    Attempts to download a private video from my channel
    """
    common_test(
        "https://www.youtube.com/watch?v=3ZNLxu1RHXc",
        "07_private_single.txt",
        unit_test={"output_dir": output_folder_path},
    )


def test_08_private_playlist():
    """
    Attempts to download a private playlist from my channel
    """
    common_test(
        "https://www.youtube.com/playlist?list=PLIeEcFsTeKOk",
        "08_private_playlist.txt",
        unit_test={"output_dir": output_folder_path},
    )


def test_09_playlist_with_private():
    """
    Downloads 1 single audio track from the playlist "YellowTube 1 private"
    Playlist contains 2 videos
        - a private video from my channel (which will not download with reasons displayed)
        - a pubic video "3 Seconds timer"
    """
    common_test(
        "https://www.youtube.com/playlist?list=PLEt4MMF2u0CE",
        "09_playlist_with_private.txt",
        replace_in_output={
            "<<<file_path_webp>>>": os.path.join(
                output_folder_path, "3 seconds timer.webp"
            ),
            "<<<file_path_webm>>>": os.path.join(
                output_folder_path, "3 seconds timer.webm"
            ),
            "<<<file_path_mp3>>>": os.path.join(
                output_folder_path, "3 seconds timer.mp3"
            ),
        },
        unit_test={"output_dir": output_folder_path},
    )


def common_test(
    url,
    expected_file_name,
    replace_in_output: dict = None,
    unit_test=None,
    is_downloading=True,
):
    # Reset the actual output in case populated from previous test
    global actual_output
    actual_output = None

    # Clear output folder
    for entry in os.listdir(output_folder_path):
        full_path = os.path.join(output_folder_path, entry)
        # print(f"File to remove: '{full_path}'")
        os.remove(full_path)

    app = App(unit_test)

    # Get expected output
    expected_output = None
    with open(f"unit_testing/{expected_file_name}", "r", encoding="utf-8") as file:
        expected_output = file.read()
    # Fill in the expected output paths, so developer's absolute paths are not pushed :)
    if replace_in_output is not None:
        for k, v in replace_in_output.items():
            expected_output = expected_output.replace(k, v)

    def process_testing():
        """Will try to get a action from the queue, either: s='set text', d='download', g='get output text'
        Calls itself recursively until the thread is finished and the queue is empty
        """
        print("process_testing")
        # Wait for main window
        # if not app.winfo_exists():
        #     print("winfo not existing yet")
        #     # Wait another 100ms and check again
        #     app.after(100, process_testing)
        #     return
        # print("winfo ready")

        # Wait for entry text
        if app.entry_text is None:
            print("entry_text not ready yet")
            # Wait another 100ms and check again
            app.after(100, process_testing)
            return
        print("entry_text ready")

        # Set url
        app.entry_text.set(url)
        print("url set")

        def click_download():
            app.download_button.invoke()
            print(f"{datetime.datetime.now()} download just clicked")

            if is_downloading:
                app.after(100, wait_for_thread)
            else:
                app.after(200, get_output_and_exit)

        # Click download button
        print(f"{datetime.datetime.now()} before download clicked")
        app.after(1000, click_download)

    def wait_for_thread():
        if app.thread.is_alive():
            app.after(1000, wait_for_thread)
            return
        wait_for_queue()

    def wait_for_queue():
        print("Wait for queue to finish processing")
        if not app.output_queue.empty():
            print(f"len app.output_queue={app.output_queue.qsize()}")
            app.after(100, wait_for_queue)
            return
        get_output_and_exit()

    def get_output_and_exit():
        global actual_output, close_id
        # Get and compare output
        actual_output = app.text.get("1.0", tk.END)
        print("actual_output set")

        close_id = app.after(300, close_app)

    def close_app():
        # Quit app
        if app.thread is not None:
            app.thread.join()  # Wait for the thread to stop before closing the app

        print(f"close_id='{close_id}'")
        app.after_cancel(close_id)
        app.withdraw()
        # app.quit()
        app.destroy()
        # wait_for_destroy

    app.after(1000, process_testing)

    app.mainloop()
    # del app  # possible way to remove error 'main thread is not in main loop' that happens when multiple tests are run

    if actual_output == None:
        print("actual_output not detected possibly program was closed early")
        return

    # For debugging purposes
    with open(
        os.path.join(output_folder_path, "actual_output.txt"),
        "w",
        encoding="utf-8",
        errors="replace",
    ) as file:
        file.writelines([actual_output])

    # Assert on a line by line basis excluding lines starting with '[download] '
    expected_lines = expected_output.splitlines()
    actual_lines = actual_output.splitlines()

    # Filter by lines that don't contain ': Downloading player '
    expected_lines = [e for e in expected_lines if ": Downloading player " not in e]
    actual_lines = [e for e in actual_lines if ": Downloading player " not in e]
    # Filter by lines that don't start with '[download]  '
    expected_lines = [e for e in expected_lines if not e.startswith("[download]  ")]
    actual_lines = [e for e in actual_lines if not e.startswith("[download]  ")]
    # Filter by lines that don't start with '[download] 100'
    expected_lines = [e for e in expected_lines if not e.startswith("[download] 100")]
    actual_lines = [e for e in actual_lines if not e.startswith("[download] 100")]

    # Note: Below uses app.log instead of print as print has issues with emojis.
    # sys.stdout.reconfigure(encoding='utf-8') usually works but causing 404 here
    # todo medium probably not an issue since stdout not captured in subprocess anymore
    print("expected lines")
    for i, l in enumerate(expected_lines):
        app.log(f"'{i}, {l}'")
    print("actual lines")
    for i, l in enumerate(actual_lines):
        app.log(f"'{i}, {l}'")

    assert len(expected_lines) == len(actual_lines), "output line lengths differ"
    for i in range(len(expected_lines)):
        expected_line = expected_lines[i]
        actual_line = actual_lines[i]
        if expected_line.startswith("[download] "):
            continue
        assert expected_line == actual_line, f"{expected_line} != {actual_line}"
