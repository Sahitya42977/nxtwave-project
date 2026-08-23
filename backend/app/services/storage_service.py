import os
import shutil
from typing import Optional
from app.core.config import settings

class StorageService:
    def __init__(self):
        self.supabase_url = settings.SUPABASE_URL
        self.supabase_key = settings.SUPABASE_SERVICE_ROLE_KEY
        self.is_supabase_ready = (
            bool(self.supabase_url) 
            and "placeholder" not in self.supabase_url 
            and bool(self.supabase_key)
            and "placeholder" not in self.supabase_key
        )
        # Local fallback directory
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.local_storage_dir = os.path.join(base_dir, "storage", "documents")
        os.makedirs(self.local_storage_dir, exist_ok=True)

    async def upload_file(self, file_bytes: bytes, filename: str, content_type: str = "application/pdf") -> str:
        """
        Uploads file to Supabase Storage bucket 'documents', or stores to local storage directory.
        Returns the storage path.
        """
        storage_path = f"raw/{filename}"

        if self.is_supabase_ready:
            try:
                from supabase import create_client
                client = create_client(self.supabase_url, self.supabase_key)
                client.storage.from_("documents").upload(
                    path=storage_path,
                    file=file_bytes,
                    file_options={"content-type": content_type, "upsert": "true"}
                )
                return storage_path
            except Exception as e:
                print(f"Supabase storage upload failed, falling back to local storage: {e}")

        # Local storage fallback
        local_file_path = os.path.join(self.local_storage_dir, filename)
        with open(local_file_path, "wb") as f:
            f.write(file_bytes)

        return f"local://{filename}"

    async def delete_file(self, storage_path: str) -> bool:
        """
        Deletes file from Supabase Storage or local storage.
        """
        if self.is_supabase_ready and not storage_path.startswith("local://"):
            try:
                from supabase import create_client
                client = create_client(self.supabase_url, self.supabase_key)
                client.storage.from_("documents").remove([storage_path])
                return True
            except Exception as e:
                print(f"Supabase storage delete failed: {e}")

        # Local delete
        clean_filename = storage_path.replace("local://", "").replace("raw/", "")
        local_file_path = os.path.join(self.local_storage_dir, clean_filename)
        if os.path.exists(local_file_path):
            os.remove(local_file_path)
            return True

        return True

storage_service = StorageService()
