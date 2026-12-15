"""Convert a folder of retreat photos into WebP galleries.

Originals stay where they are. The site gets a small thumbnail and a larger
photo for each picture, under img/previous/<retreat>/.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cook"))

import cms

DEFAULT_SOURCE = Path(
    r"C:\Users\User\Desktop\New folder\wetransfer_detox-retreat-croatia-2023_2026-12-15_1537"
)

# Folder name on disk -> retreat id. A title is only needed when the retreat
# is not already on the site.
FOLDERS = [
    ("Detox Retreat Spain 2025", "spain-2025", None),
    ("Detox Retreat Croatia 2024", "croatia-2024", None),
    ("Family Detox Retreat Austria 2024", "austria-family-2024", None),
    ("Detox Retreat Rtanj 2023", "serbia-rtanj-2023", None),
    ("Detox Retreat Croatia 2023", "croatia-2023", None),
    ("Family Detox Retreat Austria 2023", "austria-family-2023", None),
    ("Healthy Weekend Switzerland 2023", "switzerland-2023", None),
    ("Detox Retreat Ohrid 2023", "ohrid-2023", "DETOX RETREAT - OHRID 2023."),
    ("Detox Retreat Croatia Istria 2022", "croatia-istra-2022", None),
    ("Detox Retreat Croatia Dalmatia 2022", "croatia-dalmatia-2022", None),
]

FULL = 1600
THUMB = 640


def pictures(folder: Path):
    found = []
    for path in folder.iterdir():
        if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}:
            found.append(path)
    return sorted(found, key=lambda path: path.name.lower())


def to_rgb(image):
    image = cms.ImageOps.exif_transpose(image)
    if getattr(image, "is_animated", False):
        image.seek(0)
    if image.mode == "RGBA":
        background = cms.Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image, mask=image.getchannel("A"))
        return background
    if image.mode != "RGB":
        return image.convert("RGB")
    return image


def save_fit(image, dest: Path, edge: int, quality: int):
    fitted = image.copy()
    fitted.thumbnail((edge, edge), cms.RESAMPLE)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fitted.save(dest, "WEBP", quality=quality, method=4)
    return fitted.size


def clear(folder: Path):
    if not folder.is_dir():
        return
    for path in folder.glob("*.webp"):
        path.unlink()


def ensure_retreat(site, retreat_id, title):
    for retreat in site["retreats"]:
        if retreat["id"] == retreat_id:
            return retreat
    retreat = {"id": retreat_id, "title": title, "photos": []}
    insert_at = len(site["retreats"])
    for index, existing in enumerate(site["retreats"]):
        if existing["id"] == "croatia-istra-2022":
            insert_at = index
            break
    site["retreats"].insert(insert_at, retreat)
    return retreat


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    if not source.is_dir():
        raise SystemExit(f"Photo folder not found: {source}")
    cms._require_pillow()
    cms.Image.MAX_IMAGE_PIXELS = None

    with cms.LOCK:
        site = cms.load_site()
        total = 0
        for folder_name, retreat_id, title in FOLDERS:
            folder = source / folder_name
            if not folder.is_dir():
                raise SystemExit(f"Missing folder: {folder}")
            retreat = ensure_retreat(site, retreat_id, title or folder_name)
            label = retreat["title"].rstrip(".")
            full_dir = cms.PUBLIC_PREVIOUS / retreat_id / "f"
            thumb_dir = cms.PUBLIC_PREVIOUS / retreat_id / "t"
            clear(full_dir)
            clear(thumb_dir)
            photos = []
            files = pictures(folder)
            print(f"{folder_name}: {len(files)} photos", flush=True)
            for index, path in enumerate(files, start=1):
                photo_id = f"{index:03d}"
                try:
                    with cms.Image.open(path) as image:
                        image.load()
                        rgb = to_rgb(image)
                        full_size = save_fit(rgb, full_dir / f"{photo_id}.webp", FULL, 76)
                        thumb_size = save_fit(rgb, thumb_dir / f"{photo_id}.webp", THUMB, 68)
                except Exception as error:
                    print(f"  skipped {path.name}: {error}", flush=True)
                    continue
                photos.append({
                    "id": photo_id,
                    "original": "",
                    "alt": f"{label}, photo {index}",
                    "published": True,
                    "webp": f"img/previous/{retreat_id}/f/{photo_id}.webp",
                    "thumb": f"img/previous/{retreat_id}/t/{photo_id}.webp",
                    "width": full_size[0],
                    "height": full_size[1],
                    "thumbWidth": thumb_size[0],
                    "thumbHeight": thumb_size[1],
                })
                if index % 10 == 0:
                    print(f"  {index}/{len(files)}", flush=True)
            retreat["photos"] = photos
            total += len(photos)
            print(f"  saved {len(photos)}", flush=True)
        cms.save_site(site)
        cms.apply_all(site)
    print(f"Done. {total} photos on the site.", flush=True)


if __name__ == "__main__":
    main()
