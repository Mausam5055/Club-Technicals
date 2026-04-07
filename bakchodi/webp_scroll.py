import argparse
from pathlib import Path
from PIL import Image, ImageOps

# Try to enable HEIC/HEIF support via pillow_heif if available
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF_AVAILABLE = True
except Exception:
    HEIF_AVAILABLE = False

SUPPORTED_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', '.heic', '.heif'}

def process_image(input_path: Path, output_dir: Path, size=(1080, 1350), quality=90, overwrite=False):
    if not input_path.exists():
        print(f"Skipping (not found): {input_path}")
        return None

    ext = input_path.suffix.lower()
    if ext not in SUPPORTED_EXTS:
        print(f"Skipping (unsupported ext): {input_path}")
        return None

    if ext in {'.heic', '.heif'} and not HEIF_AVAILABLE:
        print(f"Skipping (HEIC/HEIF requires pillow-heif): {input_path}")
        return None

    try:
        with Image.open(input_path) as im:
            im = im.convert('RGB')
            im = ImageOps.fit(im, size, Image.Resampling.LANCZOS, centering=(0.5, 0.5))

            output_dir.mkdir(parents=True, exist_ok=True)
            out_name = input_path.stem + '.webp'
            out_path = output_dir / out_name

            if out_path.exists() and not overwrite:
                print(f"Skipping (exists): {out_path}")
                return out_path

            im.save(out_path, 'WEBP', quality=quality, method=6)
            print(f"Saved: {out_path}")
            return out_path
    except Exception as e:
        print(f"Failed to process {input_path}: {e}")
        return None

def process_path(path: Path, output_dir: Path, size=(1080,1350), quality=90, overwrite=False):
    if path.is_file():
        process_image(path, output_dir, size=size, quality=quality, overwrite=overwrite)
    elif path.is_dir():
        for entry in sorted(path.iterdir()):
            if entry.is_file() and entry.suffix.lower() in SUPPORTED_EXTS:
                process_image(entry, output_dir, size=size, quality=quality, overwrite=overwrite)
    else:
        print(f"Invalid path: {path}")

def parse_args():
    p = argparse.ArgumentParser(description='Convert images to 1080x1350 WEBP (4:5, center-crop).')
    p.add_argument('input', type=str, help='Input file or directory')
    p.add_argument('-o', '--output', type=str, default=None, help='Output directory (default: same folder as input or create "webp_1080x1350" inside directory)')
    p.add_argument('-q', '--quality', type=int, default=90, help='WEBP quality (0-100)')
    p.add_argument('--overwrite', action='store_true', help='Overwrite existing files in output')
    return p.parse_args()

def main():
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    if args.output:
        output_dir = Path(args.output).expanduser().resolve()
    else:
        output_dir = input_path.parent if input_path.is_file() else (input_path / 'webp_1080x1350')

    process_path(input_path, output_dir, size=(1080,1350), quality=args.quality, overwrite=args.overwrite)

if __name__ == '__main__':
    main()
