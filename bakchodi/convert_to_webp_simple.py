import argparse
from pathlib import Path
from PIL import Image

# Try to enable HEIC/HEIF support via pillow_heif if available
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF_AVAILABLE = True
except Exception:
    HEIF_AVAILABLE = False

SUPPORTED_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', '.heic', '.heif'}

def convert_file(input_path: Path, output_dir: Path, quality=90, lossless=False, overwrite=False):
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
            # preserve original pixels and mode where possible
            if im.mode not in ('RGB', 'RGBA'):
                im = im.convert('RGB')

            output_dir.mkdir(parents=True, exist_ok=True)
            out_path = output_dir / (input_path.stem + '.webp')

            if out_path.exists() and not overwrite:
                print(f"Skipping (exists): {out_path}")
                return out_path

            # Do NOT preserve EXIF or orientation metadata — this ensures the saved WEBP never triggers rotation
            save_kwargs = {}
            if lossless:
                save_kwargs['lossless'] = True
            else:
                save_kwargs['quality'] = int(quality)

            im.save(out_path, 'WEBP', **save_kwargs)
            print(f"Saved: {out_path}")
            return out_path
    except Exception as e:
        print(f"Failed to convert {input_path}: {e}")
        return None

def process_path(path: Path, output_dir: Path, quality=90, lossless=False, overwrite=False):
    if path.is_file():
        convert_file(path, output_dir, quality=quality, lossless=lossless, overwrite=overwrite)
    elif path.is_dir():
        for entry in sorted(path.iterdir()):
            if entry.is_file() and entry.suffix.lower() in SUPPORTED_EXTS:
                convert_file(entry, output_dir, quality=quality, lossless=lossless, overwrite=overwrite)
    else:
        print(f"Invalid path: {path}")

def parse_args():
    p = argparse.ArgumentParser(description='Convert images to WEBP (preserve dimensions).')
    p.add_argument('input', type=str, help='Input file or directory')
    p.add_argument('-o', '--output', type=str, default=None, help='Output directory (default: same folder as input or create "webp_only" inside directory)')
    p.add_argument('-q', '--quality', type=int, default=90, help='WEBP quality (0-100). Ignored if --lossless is used.')
    p.add_argument('--lossless', action='store_true', help='Save WEBP losslessly (overrides quality).')
    p.add_argument('--overwrite', action='store_true', help='Overwrite existing files in output')
    return p.parse_args()

def main():
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    if args.output:
        output_dir = Path(args.output).expanduser().resolve()
    else:
        output_dir = input_path.parent if input_path.is_file() else (input_path / 'webp_only')

    process_path(input_path, output_dir, quality=args.quality, lossless=args.lossless, overwrite=args.overwrite)

if __name__ == '__main__':
    main()
