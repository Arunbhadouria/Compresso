import json
import struct
import os
from typing import Tuple, Dict, Any
from .strategy import CompressionStrategy, HuffmanStrategy
from .utils import FileManager

MAGIC_NUMBER = b'HUFF'

class CompressionEngine:
    def __init__(self, strategy: CompressionStrategy):
        self.strategy = strategy
    def compress_file(self, input_path: str, output_path: str, original_filename: str) -> Dict[str, Any]:
        data = FileManager.read_binary(input_path)
        extension = os.path.splitext(original_filename)[1]
        compressed_data, metadata = self.strategy.compress(data, extension=extension)
        
        # Prepare the .huff file format:
        # MAGIC_NUMBER (4 bytes)
        # Header length (4 bytes, unsigned int)
        # Header (JSON string: {ext, size, tree, padding})
        # Compressed bitstream (bytes)
        
        header = {
            "ext": extension,
            "size": metadata["original_size"],
            "tree": metadata["tree"],
            "padding": metadata["padding"]
        }
        header_json = json.dumps(header).encode('utf-8')
        header_len = len(header_json)
        
        with open(output_path, 'wb') as f:
            f.write(MAGIC_NUMBER)
            f.write(struct.pack('I', header_len))
            f.write(header_json)
            f.write(compressed_data)
        
        return header

class DecompressionEngine:
    def __init__(self, strategy: CompressionStrategy):
        self.strategy = strategy

    def decompress_file(self, input_path: str, output_folder: str) -> str:
        with open(input_path, 'rb') as f:
            magic = f.read(4)
            if magic != MAGIC_NUMBER:
                raise ValueError("Invalid file format. Magic number mismatch.")
            
            header_len_bytes = f.read(4)
            header_len = struct.unpack('I', header_len_bytes)[0]
            header_json = f.read(header_len).decode('utf-8')
            header = json.loads(header_json)
            
            compressed_data = f.read()
            
        metadata = {
            "tree": header["tree"],
            "original_size": header["size"],
            "padding": header["padding"]
        }
        
        decompressed_data = self.strategy.decompress(compressed_data, metadata)
        
        # Determine output filename
        original_ext = header.get("ext", "")
        # Remove .huff from filename if present
        base_name = os.path.basename(input_path)
        if base_name.endswith('.huff'):
            base_name = base_name[:-5]
        
        output_filename = f"decompressed_{base_name}{original_ext}"
        output_path = os.path.join(output_folder, output_filename)
        
        FileManager.write_binary(output_path, decompressed_data)
        return output_path

import os
