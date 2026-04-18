import os
import shutil
from typing import Tuple
from werkzeug.utils import secure_filename

class FileManager:
    @staticmethod
    def save_upload(file, upload_folder: str, user_id: str = "guest") -> str:
        filename = secure_filename(file.filename)
        user_folder = os.path.join(upload_folder, user_id)
        os.makedirs(user_folder, exist_ok=True)
        path = os.path.join(user_folder, filename)
        file.save(path)
        return path

    @staticmethod
    def read_binary(path: str) -> bytes:
        with open(path, 'rb') as f:
            return f.read()

    @staticmethod
    def write_binary(path: str, data: bytes):
        with open(path, 'wb') as f:
            f.write(data)

    @staticmethod
    def get_file_size(path: str) -> int:
        return os.path.getsize(path)

class StatisticsManager:
    @staticmethod
    def calculate_stats(original_size: int, compressed_size: int) -> dict:
        if original_size == 0:
            return {
                "original_size": 0,
                "compressed_size": 0,
                "ratio": 0,
                "saved": 0
            }
        
        ratio = compressed_size / original_size
        saved_percent = (1 - ratio) * 100
        
        return {
            "original_size": original_size,
            "compressed_size": compressed_size,
            "ratio": round(ratio, 4),
            "saved": round(saved_percent, 2)
        }
