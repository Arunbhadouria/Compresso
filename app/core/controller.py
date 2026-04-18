from .engine import CompressionEngine, DecompressionEngine
from .strategy import HuffmanStrategy, AudioCompressionStrategy
from .utils import FileManager, StatisticsManager
from models import db, FileRecord
import os
import struct
import json

class CompressionApp:
    def __init__(self, upload_folder: str, processed_folder: str):
        self.upload_folder = upload_folder
        self.processed_folder = processed_folder

    def _get_strategy_for_compression(self, filename: str):
        ext = os.path.splitext(filename)[1].lower()
        audio_exts = {'.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac'}
        if ext in audio_exts:
            return AudioCompressionStrategy()
        return HuffmanStrategy()

    def _get_strategy_for_decompression(self, input_path: str):
        # Peak into the file to see if it's audio mode
        from .engine import MAGIC_NUMBER
        try:
            with open(input_path, 'rb') as f:
                magic = f.read(4)
                if magic != MAGIC_NUMBER:
                    return HuffmanStrategy() # Default or error later
                
                header_len_bytes = f.read(4)
                if not header_len_bytes: return HuffmanStrategy()
                header_len = struct.unpack('I', header_len_bytes)[0]
                header_json = f.read(header_len).decode('utf-8')
                header = json.loads(header_json)
                
                if header.get("audio_mode") or "original_ext" in header:
                    # Note: I should probably update engine.py to include all metadata in header
                    # For now, if original_ext is there, it's likely audio strategy
                    return AudioCompressionStrategy()
        except:
            pass
        return HuffmanStrategy()

    def process_request(self, file, mode: str, user_id: int = None):
        user_str = str(user_id) if user_id else "guest"
        input_path = FileManager.save_upload(file, self.upload_folder, user_str)
        original_filename = os.path.basename(input_path)
        
        user_processed_folder = os.path.join(self.processed_folder, user_str)
        os.makedirs(user_processed_folder, exist_ok=True)

        if mode == 'compress':
            strategy = self._get_strategy_for_compression(original_filename)
            compressor = CompressionEngine(strategy)
            
            output_filename = original_filename + ".huff"
            output_path = os.path.join(user_processed_folder, output_filename)
            header = compressor.compress_file(input_path, output_path, original_filename)
            
            original_size = FileManager.get_file_size(input_path)
            compressed_size = FileManager.get_file_size(output_path)
            stats = StatisticsManager.calculate_stats(original_size, compressed_size)
            
            if user_id:
                record = FileRecord(
                    filename=output_filename,
                    original_size=original_size,
                    compressed_size=compressed_size,
                    mode='compress',
                    user_id=user_id
                )
                db.session.add(record)
                db.session.commit()
            
            return {
                "success": True,
                "filename": f"{user_str}/{output_filename}",
                "stats": stats,
                "mode": "compress"
            }
        elif mode == 'decompress':
            try:
                strategy = self._get_strategy_for_decompression(input_path)
                decompressor = DecompressionEngine(strategy)
                
                output_path = decompressor.decompress_file(input_path, user_processed_folder)
                output_filename = os.path.basename(output_path)
                
                if user_id:
                    record = FileRecord(
                        filename=output_filename,
                        mode='decompress',
                        user_id=user_id
                    )
                    db.session.add(record)
                    db.session.commit()

                return {
                    "success": True,
                    "filename": f"{user_str}/{output_filename}",
                    "mode": "decompress"
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e)
                }
        else:
            return {"success": False, "error": "Invalid mode"}
