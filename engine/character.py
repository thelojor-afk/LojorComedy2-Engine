from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CHARACTER_DIR = ROOT / "characters" / "budi"

PARTS = [
    "head", "hair", "body",
    "left_arm", "right_arm",
    "left_hand", "right_hand",
    "left_leg", "right_leg",
    "left_foot", "right_foot"
]

EXPRESSIONS = [
    "neutral", "happy", "surprised",
    "angry", "sad", "laughing"
]

def initialize():
    for part in PARTS:
        (CHARACTER_DIR / "parts" / part).mkdir(
            parents=True, exist_ok=True
        )

    for expression in EXPRESSIONS:
        (CHARACTER_DIR / "expressions" / expression).mkdir(
            parents=True, exist_ok=True
        )

def inspect_source():
    folder = CHARACTER_DIR / "source"
    images = list(folder.glob("*.png"))

    print("\nLOJOR COMEDY 2.0 - CHARACTER PIPELINE")
    print("Karakter: Budi")
    print("Bagian tubuh:", len(PARTS))
    print("Ekspresi:", len(EXPRESSIONS))
    print("Gambar sumber:", len(images))

    for image in images:
        try:
            with Image.open(image) as img:
                print(f"- {image.name}: {img.size}, {img.mode}")
        except Exception as error:
            print(f"- Gagal membaca {image.name}: {error}")

    if not images:
        print("\nBelum ada gambar karakter.")
        print("Masukkan gambar PNG karakter ke:")
        print(folder)

if __name__ == "__main__":
    initialize()
    inspect_source()
