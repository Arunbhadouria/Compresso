import heapq
import json
import os
from typing import Dict, List, Optional, Tuple

class HuffmanNode:
    _id_counter = 0

    def __init__(self, char: Optional[int], freq: int):
        self.char = char
        self.freq = freq
        self.left: Optional[HuffmanNode] = None
        self.right: Optional[HuffmanNode] = None
        self.id = HuffmanNode._id_counter
        HuffmanNode._id_counter += 1

    def __lt__(self, other: 'HuffmanNode'):
        if self.freq == other.freq:
            # Tie-breaker for deterministic tree building
            if self.char is not None and other.char is not None:
                return self.char < other.char
            return self.id < other.id
        return self.freq < other.freq

    def to_dict(self):
        return {
            'id': self.id,
            'char': chr(self.char) if self.char is not None else None,
            'freq': self.freq,
            'left': self.left.id if self.left else None,
            'right': self.right.id if self.right else None
        }

class HuffmanTree:
    def __init__(self):
        self.root: Optional[HuffmanNode] = None
        self.codes: Dict[int, str] = {}
        self.reverse_codes: Dict[str, int] = {}
        self.journal: List[Dict] = []

    def build_from_frequencies(self, frequencies: Dict[int, int], capture_journal: bool = False):
        HuffmanNode._id_counter = 0  # Reset for deterministic journaling
        self.journal = []
        
        heap = [HuffmanNode(char, freq) for char, freq in frequencies.items()]
        heapq.heapify(heap)

        if not heap:
            return

        if capture_journal:
            self.journal.append({
                'step': 'initial',
                'heap': [n.to_dict() for n in heap]
            })

        if len(heap) == 1:
            node = heapq.heappop(heap)
            self.root = HuffmanNode(None, node.freq)
            self.root.left = node
            if capture_journal:
                self.journal.append({
                    'step': 'merge',
                    'node1': node.to_dict(),
                    'node2': None,
                    'parent': self.root.to_dict(),
                    'heap': [self.root.to_dict()]
                })
        else:
            while len(heap) > 1:
                node1 = heapq.heappop(heap)
                node2 = heapq.heappop(heap)
                merged = HuffmanNode(None, node1.freq + node2.freq)
                merged.left = node1
                merged.right = node2
                heapq.heappush(heap, merged)
                
                if capture_journal:
                    self.journal.append({
                        'step': 'merge',
                        'node1': node1.to_dict(),
                        'node2': node2.to_dict(),
                        'parent': merged.to_dict(),
                        'heap': [n.to_dict() for n in heap]
                    })
            self.root = heapq.heappop(heap)

        self._generate_codes(self.root, "")

    def _generate_codes(self, node: Optional[HuffmanNode], current_code: str):
        if node is None:
            return

        if node.char is not None:
            self.codes[node.char] = current_code
            self.reverse_codes[current_code] = node.char
            return

        self._generate_codes(node.left, current_code + "0")
        self._generate_codes(node.right, current_code + "1")

    def serialize_tree(self) -> str:
        """Serializes the tree into a JSON structure of frequencies (simple approach)."""
        # Alternatively, we could serialize the structure itself, but frequencies are enough to rebuild
        # the same deterministic tree if we use a stable sort or specific rules.
        # For simplicity and robustness, let's store the frequency map.
        # However, the prompt mentions 'Serialized tree'. Let's do a recursive serialization.
        def _serialize(node):
            if node.char is not None:
                return {'c': node.char}
            return {'l': _serialize(node.left), 'r': _serialize(node.right)}
        
        if not self.root:
            return ""
        return json.dumps(_serialize(self.root))

    def deserialize_tree(self, tree_data: str):
        data = json.loads(tree_data)
        def _deserialize(d):
            if 'c' in d:
                return HuffmanNode(d['c'], 0)
            node = HuffmanNode(None, 0)
            node.left = _deserialize(d['l'])
            node.right = _deserialize(d['r'])
            return node
        
        self.root = _deserialize(data)
        self.codes = {}
        self.reverse_codes = {}
        self._generate_codes(self.root, "")
