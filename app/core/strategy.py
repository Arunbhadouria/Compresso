from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any
import io
import os
from .huffman import HuffmanTree

# Import pydub conditionally to avoid errors if ffmpeg is missing during load
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

class CompressionStrategy(ABC):
    @abstractmethod
    def compress(self, data: bytes, **kwargs) -> Tuple[bytes, Dict[str, Any]]:
        pass

    @abstractmethod
    def decompress(self, compressed_data: bytes, metadata: Dict[str, Any]) -> bytes:
        pass

class HuffmanStrategy(CompressionStrategy):
    def compress(self, data: bytes, **kwargs) -> Tuple[bytes, Dict[str, Any]]:
        if not data:
            return b"", {"tree": "", "original_size": 0, "padding": 0}

        frequencies = {}
        for byte in data:
            frequencies[byte] = frequencies.get(byte, 0) + 1

        tree = HuffmanTree()
        tree.build_from_frequencies(frequencies)

        bit_string = "".join(tree.codes[byte] for byte in data)
        padding = (8 - len(bit_string) % 8) % 8
        bit_string += "0" * padding

        byte_array = bytearray()
        for i in range(0, len(bit_string), 8):
            byte_array.append(int(bit_string[i:i+8], 2))

        metadata = {
            "tree": tree.serialize_tree(),
            "original_size": len(data),
            "padding": padding
        }
        return bytes(byte_array), metadata

    def decompress(self, compressed_data: bytes, metadata: Dict[str, Any]) -> bytes:
        if metadata["original_size"] == 0:
            return b""

        tree = HuffmanTree()
        tree.deserialize_tree(metadata["tree"])
        padding = metadata.get("padding", 0)

        bit_string = ""
        for byte in compressed_data:
            bit_string += bin(byte)[2:].zfill(8)

        if padding > 0:
            bit_string = bit_string[:-padding]

        result = bytearray()
        current_node = tree.root
        for bit in bit_string:
            if bit == '0':
                current_node = current_node.left
            else:
                current_node = current_node.right

            if current_node.char is not None:
                result.append(current_node.char)
                current_node = tree.root

        return bytes(result)

class AudioCompressionStrategy(CompressionStrategy):
    def __init__(self, bitrate="64k"):
        self.bitrate = bitrate

    def compress(self, data: bytes, **kwargs) -> Tuple[bytes, Dict[str, Any]]:
        if not PYDUB_AVAILABLE:
            raise ImportError("pydub is not installed.")
        
        extension = kwargs.get('extension', '.wav').lower().replace('.', '')
        # Special case for m4a/aac
        if extension == 'm4a':
            extension = 'm4a'
        
        try:
            audio = AudioSegment.from_file(io.BytesIO(data), format=extension)
            
            output = io.BytesIO()
            # We compress to mp3 as an intermediate efficient format
            audio.export(output, format="mp3", bitrate=self.bitrate)
            compressed_data = output.getvalue()
            
            metadata = {
                "original_size": len(data),
                "original_ext": extension,
                "tree": "", # Not used for audio
                "padding": 0, # Not used for audio
                "audio_mode": True
            }
            return compressed_data, metadata
        except Exception as e:
            # Fallback or re-raise
            raise RuntimeError(f"Audio compression failed: {str(e)}")

    def decompress(self, compressed_data: bytes, metadata: Dict[str, Any]) -> bytes:
        if not PYDUB_AVAILABLE:
            raise ImportError("pydub is not installed.")

        # If it was audio, we just return the bytes? 
        # Actually, for consistency with 'decompressing' to original extension,
        # we might want to transcode back, but that's expensive.
        # For now, let's just return the bytes. The engine will save it with 'original_ext'.
        # Wait, if we compressed to MP3 and original was WAV, returning MP3 bytes as .wav
        # is what I discussed. Let's try to transcode back to original if it wasn't MP3.
        
        original_ext = metadata.get("original_ext", "mp3")
        if original_ext == "mp3":
            return compressed_data
            
        try:
            audio = AudioSegment.from_file(io.BytesIO(compressed_data), format="mp3")
            output = io.BytesIO()
            audio.export(output, format=original_ext)
            return output.getvalue()
        except:
            # If transcoding back fails, just return the compressed bytes
            return compressed_data
