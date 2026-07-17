from typing import List, Dict, Any, Optional
import re
import hashlib

class HierarchyBuilder:
    """
    Converts raw text blocks (with metadata) into a hierarchical document tree.
    """
    
    def __init__(self, blocks: List[Dict[str, Any]]):
        self.blocks = blocks
        self.tree = []
        self.current_stack = []
        self.node_counter = 0
    
    def build(self) -> List[Dict[str, Any]]:
        self.tree = []
        self.current_stack = []
        self.node_counter = 0
        
        for block in self.blocks:
            text = block["text"].strip()
            font_size = block["font_size"]
            
            if not text:
                continue
            
            heading_level = self._detect_heading_level(text, font_size)
            
            if heading_level:
                node = self._create_node(block, heading_level)
                parent = self._find_parent(heading_level)
                if parent:
                    parent["children"].append(node)
                else:
                    self.tree.append(node)
                self._update_stack(node, heading_level)
            else:
                self._attach_body_text(block)
        
        # ----- FIX: Recompute hashes with full content (heading + body) -----
        self._finalize_hashes()
        
        return self.tree
    
    def _detect_heading_level(self, text: str, font_size: float) -> Optional[int]:
        numbering_match = re.match(r'^(\d+)(?:\.(\d+))?(?:\.(\d+))?\.?\s+', text)
        if numbering_match:
            groups = numbering_match.groups()
            if groups[0] and groups[1] is None:
                return 1
            elif groups[0] and groups[1] and groups[2] is None:
                return 2
            elif groups[0] and groups[1] and groups[2]:
                return 3
        
        if font_size >= 18.0:
            return 1
        elif font_size >= 14.0:
            return 2
        elif font_size >= 12.0:
            return 3
        
        if text.isupper() and len(text) < 60 and font_size >= 12.0:
            return 2
        
        return None
    
    def _find_parent(self, heading_level: int) -> Optional[Dict[str, Any]]:
        if not self.current_stack:
            return None
        for node in reversed(self.current_stack):
            if node["level"] < heading_level:
                return node
        return None
    
    def _update_stack(self, node: Dict[str, Any], heading_level: int):
        while self.current_stack and self.current_stack[-1]["level"] >= heading_level:
            self.current_stack.pop()
        self.current_stack.append(node)
    
    def _create_node(self, block: Dict[str, Any], level: int) -> Dict[str, Any]:
        self.node_counter += 1
        # Temporary hash based only on heading – will be recomputed later
        return {
            "id": f"node_{self.node_counter}",
            "heading": block["text"].strip(),
            "level": level,
            "body_text": "",
            "children": [],
            "content_hash": self._compute_hash(block["text"]),  # placeholder
            "page": block["page"],
            "font_size": block["font_size"],
            "y_position": block["y_position"]
        }
    
    def _attach_body_text(self, block: Dict[str, Any]):
        if self.current_stack:
            current_node = self.current_stack[-1]
            text_to_add = block["text"].strip()
            if current_node["body_text"]:
                current_node["body_text"] += " " + text_to_add
            else:
                current_node["body_text"] = text_to_add
    
    def _compute_hash(self, text: str) -> str:
        """Compute SHA-256 hash of given text and return first 16 hex chars."""
        return hashlib.sha256(text.strip().encode()).hexdigest()[:16]
    
    def _finalize_hashes(self):
        """Recursively recompute hashes for all nodes using heading + body."""
        def rec(node):
            full_content = node["heading"] + " " + node.get("body_text", "")
            node["content_hash"] = self._compute_hash(full_content)
            for child in node.get("children", []):
                rec(child)
        for root in self.tree:
            rec(root)


def build_hierarchy(blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    builder = HierarchyBuilder(blocks)
    return builder.build()