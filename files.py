# files.py
from pathlib import Path
from PIL import Image
import pytesseract
import json
import csv
from io import StringIO

class FileManager:
    def __init__(self):
        self.embeddings = {}  # session embeddings for images

    # ----------------------
    # Check file exists
    # ----------------------
    def exists(self, file_path: str):
        return Path(file_path).exists()

    # ----------------------
    # Read any file
    # ----------------------
    def read_file(self, file_path: str):
        path_obj = Path(file_path)
        if not path_obj.exists():
            return f"[Error] File not found: {file_path}"
        
        try:
            suffix = path_obj.suffix.lower()
            
            if suffix in [".txt", ".md"]:
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
                    
            elif suffix == ".json":
                with open(file_path, "r", encoding="utf-8") as f:
                    return json.load(f)
                    
            elif suffix == ".csv":
                with open(file_path, newline='', encoding="utf-8") as f:
                    reader = csv.reader(f)
                    return [row for row in reader]
                    
            elif suffix in [".png", ".jpg", ".jpeg", ".bmp", ".gif"]:
                return f"[Info] Image file available: {file_path}"
                
            else:
                # Try to read as text for other file types
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
                    
        except UnicodeDecodeError:
            return f"[Info] Binary file: {file_path}"
        except Exception as e:
            return f"[Error] {e}"

    # ----------------------
    # Write content to file
    # ----------------------
    def write_file(self, file_path: str, content: str):
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return True
        except Exception as e:
            print(f"[File Write Error] {e}")
            return False

    # ----------------------
    # Embed image (OCR + session memory)
    # ----------------------
    def embed_image(self, file_path: str, name: str = None, memory=None):
        """
        Process image with OCR and store embeddings
        If memory provided, stores persistently; otherwise only in session
        """
        path_obj = Path(file_path)
        if not path_obj.exists():
            print(f"[Error] Image not found: {file_path}")
            return None

        image_name = name or path_obj.name

        # Check if already in persistent memory
        if memory and memory.get_image_embedding(image_name):
            return memory.get_image_embedding(image_name)

        try:
            # OCR text extraction
            img = Image.open(file_path)
            text = pytesseract.image_to_string(img)
            emb = {
                "file": str(path_obj),
                "name": image_name,
                "ocr_text": text,
                "size": f"{img.size[0]}x{img.size[1]}",
                "format": img.format
            }

            # Save in session embeddings
            self.embeddings[image_name] = emb

            # Save persistent memory if available
            if memory:
                memory.add_image_embedding(image_name, emb)
                print(f"[FileManager] Image '{image_name}' embedded persistently with OCR.")
            else:
                print(f"[FileManager] Image '{image_name}' embedded in session with OCR.")

            return emb
            
        except Exception as e:
            print(f"[Error] Failed to embed image: {e}")
            return None

    # ----------------------
    # Get embedded image info
    # ----------------------
    def get_embedding(self, name: str):
        return self.embeddings.get(name, None)

    # ----------------------
    # Summarize text or OCR from file
    # ----------------------
    def summarize_file(self, file_path: str):
        content = self.read_file(file_path)
        
        if isinstance(content, str) and content.startswith("[Error]"):
            return content

        # If it's an image with embedding
        for emb_name, emb in self.embeddings.items():
            if emb["file"] == str(file_path):
                return f"OCR Text from '{emb_name}':\n{emb['ocr_text']}"

        # Handle different content types
        if isinstance(content, list):  # CSV data
            return f"CSV with {len(content)} rows, {len(content[0]) if content else 0} columns"
        elif isinstance(content, dict):  # JSON data
            return f"JSON object with keys: {list(content.keys())}"
        elif isinstance(content, str):  # Text data
            return content[:300] + ("..." if len(content) > 300 else "")
        else:
            return str(content)[:300]