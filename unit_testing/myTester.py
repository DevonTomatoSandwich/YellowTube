from colorama import Fore, Style
import os
import importlib.util
import pathlib
from inspect import getmembers, isfunction
import sys
import subprocess

# todo last tidy after next commit
# Add the root directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

tests_count = 0
tests_passed = 0


def list_files_recursive(path="."):
    global tests_count, tests_passed
    for entry in os.listdir(path):
        full_path = os.path.join(path, entry)
        # print(f"full_path = {full_path}")
        if os.path.isdir(full_path):
            list_files_recursive(full_path)
        else:
            if os.path.abspath(full_path) == os.path.abspath(__file__):
                continue  # skip this test runner file, as executing this causes infinite loop
            if full_path.endswith(".py"):

                file_name_no_ext = pathlib.Path(full_path).stem

                spec = importlib.util.spec_from_file_location(
                    file_name_no_ext, full_path
                )

                # creates a new module based on spec
                foo = importlib.util.module_from_spec(spec)

                # executes the module in its own namespace
                # when a module is imported or reloaded.
                spec.loader.exec_module(foo)

                functions_list = getmembers(foo, isfunction)
                for name, type in functions_list:
                    if name.startswith("test_"):
                        tests_count += 1
                        print(f"Found test '{foo.__name__}.{name}'")

                        # runs the individual test method in its own process
                        # because pytest/tkinter is messing up when tests run together
                        result = subprocess.run(["pytest", f"{full_path}::{name}"])
                        if result.returncode == 1:
                            # An error was detected
                            print(Fore.RED + "failed")
                            print(Style.RESET_ALL, end="")
                        else:
                            # No errors
                            print(Fore.GREEN + "passed")
                            print(Style.RESET_ALL, end="")
                            tests_passed += 1


# Only search for test_ methods in files in the folder of this file
list_files_recursive(os.path.dirname(os.path.abspath(__file__)))

if tests_count == 0:
    print(Fore.RED + "NO TESTS FOUND")
    print(Style.RESET_ALL, end="")
if tests_count == tests_passed:
    print(Fore.GREEN + f"{tests_passed}/{tests_count} tests PASSED")
    print(Style.RESET_ALL, end="")
else:
    print(Fore.RED + f"{tests_passed}/{tests_count} tests PASSED")
    print(Style.RESET_ALL, end="")
