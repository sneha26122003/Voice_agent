import os
import shutil
import pathlib
from typing import Optional

class FileOps:

    @staticmethod
    def read_text(path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def write_text(path: str, content: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    @staticmethod
    def create_folder(path: str):
        os.makedirs(path, exist_ok=True)

    @staticmethod
    def delete(path: str):
        if os.path.isfile(path):
            os.remove(path)
        elif os.path.isdir(path):
            shutil.rmtree(path)

    @staticmethod
    def copy(src: str, dst: str):
        if os.path.isfile(src):
            shutil.copy2(src, dst)
        else:
            shutil.copytree(src, dst)

    @staticmethod
    def move(src: str, dst: str):
        shutil.move(src, dst)

    @staticmethod
    def list_files(directory: str, extension: Optional[str] = None) -> list[str]:
        files = []
        for item in pathlib.Path(directory).iterdir():
            if extension:
                if item.suffix.lower() == extension.lower():
                    files.append(str(item))
            else:
                files.append(str(item))
        return files

    @staticmethod
    def file_exists(path: str) -> bool:
        return os.path.exists(path)

    @staticmethod
    def get_desktop_path() -> str:
        return os.path.join(os.path.expanduser("~"), "Desktop")

    @staticmethod
    def get_downloads_path() -> str:
        return os.path.join(os.path.expanduser("~"), "Downloads")

    @staticmethod
    def open_file_with_default_app(path: str):
        os.startfile(path)