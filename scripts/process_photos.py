"""Turn photos dropped into photos-inbox/ into product images for the site.

Usage (from the repo root):
    python3 scripts/process_photos.py            # process the inbox and report
    python3 scripts/process_photos.py --prune    # also delete images of products no longer listed

How the inbox works:
  - Name each photo after the product's id in data/products.json, e.g. sonos-beam-gen-2.jpg
    (JPG, PNG or WebP).
  - Optional credit line: add a text file with the same name, e.g. sonos-beam-gen-2.txt
    containing "Photo: Sonos". Leave it out for your own photos.
Each photo is centred on a white 800x800 square, saved to assets/products/<id>.jpg and
linked from data/products.json. Processed inbox files are deleted; anything that can't be
matched or opened is left in the inbox and reported.
"""
import json, os, sys
from PIL import Image, ImageOps

INBOX, OUT, DATA = "photos-inbox", "assets/products", "data/products.json"
SIZE, EXTS = 800, {".jpg", ".jpeg", ".png", ".webp"}
KEEP = {"README.md", ".gitkeep"}


def square(path, dest):
    im = ImageOps.exif_transpose(Image.open(path))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        im = bg
    im = im.convert("RGB")
    im.thumbnail((SIZE, SIZE), Image.LANCZOS)
    canvas = Image.new("RGB", (SIZE, SIZE), "white")
    canvas.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
    canvas.save(dest, "JPEG", quality=85, optimize=True, progressive=True)


def main():
    prune = "--prune" in sys.argv
    data = json.load(open(DATA))
    products = {p["id"]: p for p in data["products"]}
    os.makedirs(INBOX, exist_ok=True)
    added, skipped, changed = [], [], False

    for name in sorted(os.listdir(INBOX)):
        stem, ext = os.path.splitext(name)
        path = os.path.join(INBOX, name)
        if name in KEEP or ext.lower() in (".txt", ".md") or not os.path.isfile(path):
            continue
        if ext.lower() not in EXTS:
            skipped.append(f"{name}: unsupported type (use JPG, PNG or WebP)")
            continue
        if stem not in products:
            skipped.append(f"{name}: no product with id '{stem}'")
            continue
        dest = f"{OUT}/{stem}.jpg"
        try:
            square(path, dest)
        except Exception as e:  # corrupt or unreadable file
            skipped.append(f"{name}: couldn't open it ({e.__class__.__name__})")
            continue
        p = products[stem]
        p["image"] = dest
        credit_file = os.path.join(INBOX, stem + ".txt")
        if os.path.exists(credit_file):
            lines = open(credit_file).read().strip().splitlines()
            credit = lines[0].strip()[:60] if lines else ""
            if credit:
                p["imageCredit"] = credit
            os.remove(credit_file)
        else:
            p.pop("imageCredit", None)
        os.remove(path)
        added.append(f"{stem}{' (' + p['imageCredit'] + ')' if p.get('imageCredit') else ''}")
        changed = True

    # Point back to the illustration if an image file has gone missing.
    for p in data["products"]:
        img = p.get("image", "")
        if img.startswith(f"{OUT}/") and not os.path.exists(img):
            p.pop("image", None); p.pop("imageCredit", None); changed = True

    listed = {f"{OUT}/{i}.jpg" for i in products}
    orphans = sorted(f"{OUT}/{f}" for f in os.listdir(OUT)
                     if f.endswith(".jpg") and f"{OUT}/{f}" not in listed)
    if prune:
        for f in orphans:
            os.remove(f)

    if changed:
        with open(DATA, "w") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")

    missing = [p["id"] for p in data["products"] if not p.get("image")]
    print("Added photos:", ", ".join(added) or "none")
    for s in skipped:
        print("Left in inbox:", s)
    if orphans:
        print(("Deleted" if prune else "Unused (run with --prune to delete)") + ":", ", ".join(orphans))
    print(f"Still using the illustration ({len(missing)}):", ", ".join(missing) or "none")


if __name__ == "__main__":
    main()
