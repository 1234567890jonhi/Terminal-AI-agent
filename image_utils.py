# image_utils.py
from pathlib import Path
import json
from datetime import datetime

class ImageUtils:
    def __init__(self, memory, files):
        """
        memory: MemoryManager instance
        files: FileManager instance
        """
        self.memory = memory
        self.files = files

    def export_all_images(self, output_file: str = None):
        """
        Export all images (persistent + session) to a single JSON file.
        """
        data = {
            "export_date": datetime.now().isoformat(),
            "summary": {}
        }

        # Persistent images
        persistent = self.memory.all_image_embeddings()
        data["persistent"] = persistent
        
        # Session-only images
        session = {k: v for k, v in self.files.embeddings.items() 
                  if k not in persistent}
        data["session"] = session
        
        # Summary stats
        data["summary"]["total_images"] = len(persistent) + len(session)
        data["summary"]["persistent_count"] = len(persistent)
        data["summary"]["session_count"] = len(session)

        # Default output path
        if not output_file:
            output_file = Path.cwd() / "image_export.json"
        else:
            output_file = Path(output_file)

        try:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
            print(f"[ImageUtils] Exported {data['summary']['total_images']} images to '{output_file}'")
            return True, output_file
        except Exception as e:
            print(f"[ImageUtils Error]: {e}")
            return False, str(e)

    def summarize_all_images(self):
        """
        Return a summary dict of all images and their OCR text length.
        """
        summary = {
            "persistent": {},
            "session": {},
            "total_count": 0,
            "total_ocr_chars": 0
        }

        # Process persistent images
        for name, emb in self.memory.all_image_embeddings().items():
            ocr_len = len(emb.get("ocr_text", ""))
            summary["persistent"][name] = {
                "ocr_length": ocr_len,
                "file": emb.get("file", "unknown"),
                "size": emb.get("size", "unknown"),
                "format": emb.get("format", "unknown")
            }
            summary["total_ocr_chars"] += ocr_len

        # Process session-only images
        for name, emb in self.files.embeddings.items():
            if name not in self.memory.all_image_embeddings():
                ocr_len = len(emb.get("ocr_text", ""))
                summary["session"][name] = {
                    "ocr_length": ocr_len,
                    "file": emb.get("file", "unknown"),
                    "size": emb.get("size", "unknown"),
                    "format": emb.get("format", "unknown")
                }
                summary["total_ocr_chars"] += ocr_len

        summary["total_count"] = len(summary["persistent"]) + len(summary["session"])
        
        return summary

    def search_images(self, query: str, case_sensitive=False):
        """
        Search image OCR text for a query
        """
        results = []
        query = query if case_sensitive else query.lower()
        
        # Check persistent images
        for name, emb in self.memory.all_image_embeddings().items():
            ocr = emb.get("ocr_text", "")
            ocr_check = ocr if case_sensitive else ocr.lower()
            if query in ocr_check:
                results.append({
                    "name": name,
                    "source": "persistent",
                    "file": emb.get("file"),
                    "match_snippet": ocr[:100] + "..." if len(ocr) > 100 else ocr
                })
        
        # Check session images
        for name, emb in self.files.embeddings.items():
            if name not in self.memory.all_image_embeddings():
                ocr = emb.get("ocr_text", "")
                ocr_check = ocr if case_sensitive else ocr.lower()
                if query in ocr_check:
                    results.append({
                        "name": name,
                        "source": "session",
                        "file": emb.get("file"),
                        "match_snippet": ocr[:100] + "..." if len(ocr) > 100 else ocr
                    })
        
        return results