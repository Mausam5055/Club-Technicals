import argparse
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

# Optional HEIC support
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF_AVAILABLE = True
except Exception:
    HEIF_AVAILABLE = False

SUPPORTED_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', '.heic', '.heif'}

def process_image(p: Path, out_dir: Path, scale=2.0, width=None, height=None,
                  keep_ratio=True, sharpen=True, enhance_contrast=1.05,
                  enhance_brightness=1.0, out_format=None, quality=95, overwrite=False):
    ext = p.suffix.lower()
    if ext not in SUPPORTED_EXTS:
        print(f"Skipping (unsupported): {p}")
        return None
    if ext in {'.heic', '.heif'} and not HEIF_AVAILABLE:
        print(f"Skipping (HEIC/HEIF requires pillow-heif): {p}")
        return None

    try:
        with Image.open(p) as im:
            # DO NOT apply EXIF rotation. Keep pixels as-is.
            orig_w, orig_h = im.size

            # target size calculation
            if width or height:
                tgt_w = width or int(orig_w * scale)
                tgt_h = height or int(orig_h * scale)
                if keep_ratio:
                    # adjust to maintain aspect ratio
                    if width and not height:
                        tgt_h = int(orig_h * (tgt_w / orig_w))
                    elif height and not width:
                        tgt_w = int(orig_w * (tgt_h / orig_h))
                    else:
                        # both provided: fit within bounds preserving ratio
                        ratio = min(tgt_w / orig_w, tgt_h / orig_h)
                        tgt_w = int(orig_w * ratio)
                        tgt_h = int(orig_h * ratio)
            else:
                tgt_w = int(orig_w * scale)
                tgt_h = int(orig_h * scale)

            # convert to RGB if needed
            if im.mode not in ('RGB', 'RGBA'):
                im = im.convert('RGB')

            # upscale with high-quality resampling
            im = im.resize((tgt_w, tgt_h), Image.Resampling.LANCZOS)

            # optional sharpening / enhancement
            if sharpen:
                im = im.filter(ImageFilter.UnsharpMask(radius=1, percent=120, threshold=3))
                im = ImageEnhance.Sharpness(im).enhance(1.1)
            if enhance_contrast and enhance_contrast != 1.0:
                im = ImageEnhance.Contrast(im).enhance(enhance_contrast)
            if enhance_brightness and enhance_brightness != 1.0:
                im = ImageEnhance.Brightness(im).enhance(enhance_brightness)

            out_dir.mkdir(parents=True, exist_ok=True)
            # determine output format and filename
            fmt = (out_format or p.suffix.lstrip('.')).lower()
            if fmt == 'jpg':
                fmt = 'jpeg'
            out_name = p.stem + '.' + fmt
            out_path = out_dir / out_name

            if out_path.exists() and not overwrite:
                print(f"Skipping (exists): {out_path}")
                return out_path

            save_kwargs = {}
            if fmt in ('jpeg', 'jpg'):
                save_kwargs.update({'quality': int(quality), 'optimize': True, 'progressive': True})
                im_to_save = im.convert('RGB')
                im_to_save.save(out_path, 'JPEG', **save_kwargs)
            elif fmt == 'webp':
                save_kwargs.update({'quality': int(quality), 'method': 6})
                im.save(out_path, 'WEBP', **save_kwargs)
            elif fmt == 'png':
                # PNG is lossless; use optimize
                im.save(out_path, 'PNG', optimize=True)
            else:
                # fallback: save with Pillow detected format
                im.save(out_path)
            print(f"Saved: {out_path}")
            return out_path
    except Exception as e:
        print(f"Failed {p}: {e}")
        return None

def process_path(path: Path, out_dir: Path, **kwargs):
    if path.is_file():
        process_image(path, out_dir, **kwargs)
    elif path.is_dir():
        for entry in sorted(path.iterdir()):
            if entry.is_file() and entry.suffix.lower() in SUPPORTED_EXTS:
                process_image(entry, out_dir, **kwargs)
    else:
        print(f"Invalid path: {path}")

def parse_args():
    p = argparse.ArgumentParser(description='Upscale images to high-quality output (no rotation).')
    p.add_argument('input', help='Input file or directory')
    p.add_argument('-o','--output', default=None, help='Output directory (default: same folder or create "upscaled")')
    p.add_argument('-s','--scale', type=float, default=2.0, help='Scale factor (default 2.0)')
    p.add_argument('--width', type=int, help='Target width in px (overrides scale for width)')
    p.add_argument('--height', type=int, help='Target height in px (overrides scale for height)')
    p.add_argument('--no-keep-ratio', action='store_true', help='Do not preserve aspect ratio when using width/height')
    p.add_argument('--no-sharpen', action='store_true', help='Disable sharpening step')
    p.add_argument('--contrast', type=float, default=1.05, help='Contrast enhancement factor (default 1.05)')
    p.add_argument('--brightness', type=float, default=1.0, help='Brightness enhancement factor (default 1.0)')
    p.add_argument('--format', choices=['png','jpeg','webp','auto'], default='auto', help='Output format (default keep original)')
    p.add_argument('-q','--quality', type=int, default=95, help='Quality for JPEG/WebP (0-100)')
    p.add_argument('--overwrite', action='store_true', help='Overwrite existing outputs')
    return p.parse_args()

def main():
    args = parse_args()
    inp = Path(args.input).expanduser().resolve()
    if args.output:
        out_dir = Path(args.output).expanduser().resolve()
    else:
        # changed: always create a dedicated "upscaled" folder for file inputs to avoid overwriting source
        # previous behavior used input.parent for single files which caused skipping when names matched.
        out_dir = inp.parent if not inp.is_file() else (inp.parent / 'upscaled')

    out_format = None if args.format == 'auto' else args.format

    # safety: if user explicitly set output dir that equals input parent and would overwrite source,
    # move to 'upscaled' unless --overwrite is used.
    if inp.is_file() and out_dir == inp.parent and not args.overwrite and args.output:
        # ensure we don't accidentally overwrite input file with identical name
        alt_dir = inp.parent / 'upscaled'
        print(f"Warning: output directory equals source folder and --overwrite not set; using '{alt_dir}' to avoid overwriting.")
        out_dir = alt_dir

    process_path(inp, out_dir,
                 scale=args.scale,
                 width=args.width,
                 height=args.height,
                 keep_ratio=not args.no_keep_ratio,
                 sharpen=not args.no_sharpen,
                 enhance_contrast=args.contrast,
                 enhance_brightness=args.brightness,
                 out_format=out_format,
                 quality=args.quality,
                 overwrite=args.overwrite)

if __name__ == '__main__':
    main()
