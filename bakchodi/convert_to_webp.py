import argparse
import os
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

def process_image(input_path: Path, output_dir: Path, size=(1980, 1080), quality=90, overwrite=False, preserve_orientation=True):
    if not input_path.exists():
        print(f"Skipping (not found): {input_path}")
        return None

    if input_path.suffix.lower() not in SUPPORTED_EXTS:
        print(f"Skipping (unsupported ext): {input_path}")
        return None

    # If file is HEIC/HEIF but pillow_heif is not available, inform and skip
    if input_path.suffix.lower() in {'.heic', '.heif'} and not HEIF_AVAILABLE:
        print(f"Skipping (HEIC/HEIF requires pillow-heif): {input_path}")
        return None

    try:
        with Image.open(input_path) as im:
            # Do NOT auto-rotate by default.
            # If preserve_orientation is False, apply EXIF-based rotation (user opted in).
            if not preserve_orientation:
                im = ImageOps.exif_transpose(im)

            # Convert to RGB (webp best with RGB)
            im = im.convert('RGB')

            # Center-crop / resize to exact size preserving aspect (16:9)
            target = size
            im = ImageOps.fit(im, target, Image.Resampling.LANCZOS, centering=(0.5, 0.5))

            output_dir.mkdir(parents=True, exist_ok=True)
            out_name = input_path.stem + '.webp'
            out_path = output_dir / out_name

            if out_path.exists() and not overwrite:
                print(f"Skipping (exists): {out_path}")
                return out_path

            # Save as WEBP
            im.save(out_path, 'WEBP', quality=quality, method=6)
            print(f"Saved: {out_path}")
            return out_path
    except Exception as e:
        print(f"Failed to process {input_path}: {e}")
        return None

def process_path(path: Path, output_dir: Path, size=(1980,1080), quality=90, overwrite=False, preserve_orientation=True):
    if path.is_file():
        process_image(path, output_dir, size=size, quality=quality, overwrite=overwrite, preserve_orientation=preserve_orientation)
    elif path.is_dir():
        for entry in sorted(path.iterdir()):
            if entry.is_file() and entry.suffix.lower() in SUPPORTED_EXTS:
                process_image(entry, output_dir, size=size, quality=quality, overwrite=overwrite, preserve_orientation=preserve_orientation)
    else:
        print(f"Invalid path: {path}")

def parse_args():
    p = argparse.ArgumentParser(description='Convert images to 1980x1080 WEBP (16:9, center-crop).')
    p.add_argument('input', type=str, help='Input file or directory')
    p.add_argument('-o', '--output', type=str, default=None, help='Output directory (default: same folder as input)')
    p.add_argument('-q', '--quality', type=int, default=90, help='WEBP quality (0-100)')
    p.add_argument('--overwrite', action='store_true', help='Overwrite existing files in output')
    p.add_argument('--rotate', action='store_true', help='Apply EXIF orientation (rotate images to their canonical orientation). By default images are NOT rotated.')
    return p.parse_args()

def main():
    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()
    if args.output:
        output_dir = Path(args.output).expanduser().resolve()
    else:
        # default: if input is file -> same folder; if dir -> create "webp_converted" inside that dir
        output_dir = input_path.parent if input_path.is_file() else (input_path / 'webp_converted')

    # preserve_orientation = not args.rotate  -> default behaviour: do not rotate
    preserve_orientation = not args.rotate

    process_path(input_path, output_dir, size=(1980,1080), quality=args.quality, overwrite=args.overwrite, preserve_orientation=preserve_orientation)

if __name__ == '__main__':
    main()
