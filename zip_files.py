import zipfile
from pathlib import Path
from datetime import datetime

def zip_downloaded_files(dest_path, temp_folder_path, zip_name=None):
    if zip_name is None:
        zip_name = f"download_{datetime.now():%Y%m%d_%H%M%S}.zip"
    zip_path = Path(dest_path) / zip_name
    files = [f for f in Path(temp_folder_path).rglob("*") if f.is_file()]

    used = set()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file in files:
            if file.suffix == ".zip":
                continue
            arcname, n = file.name, 1
            while arcname in used:
                arcname = f"{file.stem}_{n}{file.suffix}"
                n += 1
            used.add(arcname)
            zipf.write(file, arcname=arcname)
