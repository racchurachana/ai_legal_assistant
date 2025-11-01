import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from django.conf import settings
import django

# ✅ Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_legal_assistant.settings')
django.setup()

from backend_app.models import LegalDocument, Admin
from utils.vector_store import create_vector_store

class PDFHandler(FileSystemEventHandler):
    def on_created(self, event):
        """Triggered when a new PDF is added to the media/legal_docs folder."""
        if event.is_directory or not event.src_path.endswith('.pdf'):
            return

        file_path = event.src_path
        filename = os.path.basename(file_path)
        print(f"\n📂 New PDF detected: {filename}")

        try:
            # Wait a moment to ensure the file is fully written
            time.sleep(2)

            # ✅ Ensure an admin exists
            admin = Admin.objects.first()
            if not admin:
                print("⚠️ No admin found in database. Please create one first.")
                return

            # ✅ Avoid duplicate database entries
            if not LegalDocument.objects.filter(title=filename).exists():
                LegalDocument.objects.create(
                    title=filename,
                    file=f'legal_docs/{filename}',
                    uploaded_by=admin
                )
                print(f"✅ Saved {filename} in database.")
            else:
                print(f"⚠️ {filename} already exists in database.")

            # ✅ Convert to vector embeddings using ChromaDB
            print(f"🧠 Embedding {filename} into ChromaDB...")
            msg = create_vector_store(file_path)
            print(msg)

        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")

if __name__ == "__main__":
    folder_path = os.path.join(settings.MEDIA_ROOT, 'legal_docs')
    os.makedirs(folder_path, exist_ok=True)

    event_handler = PDFHandler()
    observer = Observer()
    observer.schedule(event_handler, folder_path, recursive=False)
    observer.start()

    print("👀 Watching media/legal_docs/ for new PDFs...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
