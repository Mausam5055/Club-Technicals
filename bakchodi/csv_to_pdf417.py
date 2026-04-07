import csv
import re
import argparse
from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime
import pdf417gen
from PIL import Image

def is_valid_url(u: str) -> bool:
    try:
        p = urlparse(u)
        return bool(p.scheme and p.netloc)
    except Exception:
        return False

def safe_filename(name: str) -> str:
    name = name.strip()
    name = re.sub(r'[\\/:"*?<>|]+', '_', name)
    name = re.sub(r'\s+', '_', name)
    return name or datetime.now().strftime("barcode_%Y%m%d_%H%M%S")

def mm_to_px(mm: float, dpi: int) -> int:
    return int(round(mm * dpi / 25.4))

def generate_pdf417_image(text: str, width_px: int, height_px: int, scale=8, ratio=3):
    """
    Render PDF417 at a high internal scale then downsample to the exact width/height
    using LANCZOS for highest visual quality.
    """
    # Encode and render at an initial module scale
    codes = pdf417gen.encode(text, columns=6, security_level=2)
    img = pdf417gen.render_image(codes, scale=scale, ratio=ratio, padding=0, bg_color='white', fg_color='black')
    img = img.convert('RGB')

    # If the rendered image is already the target size, return directly
    if img.size == (width_px, height_px):
        return img

    # Downsample with high-quality resampling to target size
    return img.resize((width_px, height_px), Image.Resampling.LANCZOS)

def process_csv(csv_path: Path, out_dir: Path, dpi: int = 600,
                barcode_mm_w: float = 260.0, barcode_mm_h: float = 76.0,
                margin_mm: float = 10.0, overwrite: bool=False,
                initial_scale:int=8, initial_ratio:int=3):
    out_dir.mkdir(parents=True, exist_ok=True)
    px_w = mm_to_px(barcode_mm_w, dpi)
    px_h = mm_to_px(barcode_mm_h, dpi)
    m_px = mm_to_px(margin_mm, dpi)
    canvas_w = px_w + 2 * m_px
    canvas_h = px_h + 2 * m_px

    with csv_path.open(newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)

    if len(rows) <= 1:
        print("CSV contains no data rows (needs at least 2 rows including header).")
        return

    # start from second row (index 1)
    for idx, row in enumerate(rows[1:], start=2):
        if len(row) < 2:
            print(f"Skipping row {idx}: not enough columns")
            continue
        name, url = row[0].strip(), row[1].strip()
        if not name:
            print(f"Skipping row {idx}: empty name")
            continue
        if not url:
            print(f"Skipping row {idx}: empty url")
            continue
        if not is_valid_url(url):
            print(f"Skipping row {idx}: invalid URL '{url}'")
            continue

        filename = safe_filename(name) + '.png'
        out_path = out_dir / filename
        if out_path.exists() and not overwrite:
            print(f"Skipping (exists): {out_path}")
            continue

        try:
            # Render at high-quality and downsample to exact physical size in pixels
            inner_img = generate_pdf417_image(url, px_w, px_h, scale=initial_scale, ratio=initial_ratio)

            # create canvas with white background and paste inner image at margin
            canvas = Image.new('RGB', (canvas_w, canvas_h), 'white')
            canvas.paste(inner_img, (m_px, m_px))

            # Save as PNG (lossless) with optimization and DPI metadata for printing/scaling accuracy
            canvas.save(out_path, 'PNG', optimize=True, dpi=(dpi, dpi))
            print(f"Saved: {out_path}")
        except Exception as e:
            print(f"Failed row {idx} ({name}): {e}")

def parse_args():
    p = argparse.ArgumentParser(description='Convert CSV (name,url) to PDF417 images.')
    p.add_argument('csv', help='Path to CSV file (first row is header, data starts on row 2)')
    p.add_argument('-o','--out', default=None, help='Output directory (default: csv parent / "pdf417_out")')
    p.add_argument('--dpi', type=int, default=600, help='DPI used to convert mm to pixels (default 600 for high quality)')
    p.add_argument('--width-mm', type=float, default=260.0, help='Barcode length in mm (default 260)')
    p.add_argument('--height-mm', type=float, default=76.0, help='Barcode height in mm (default 76)')
    p.add_argument('--margin-mm', type=float, default=10.0, help='Margin in mm around barcode (default 10)')
    p.add_argument('--overwrite', action='store_true', help='Overwrite existing files')
    p.add_argument('--scale', type=int, default=8, help='Initial pdf417gen scale (default 8 for high quality)')
    p.add_argument('--ratio', type=int, default=3, help='Initial pdf417gen ratio (default 3)')
    return p.parse_args()

def main():
    args = parse_args()
    csv_path = Path(args.csv).expanduser().resolve()
    if not csv_path.exists():
        print(f"CSV file not found: {csv_path}")
        return
    out_dir = Path(args.out).expanduser().resolve() if args.out else (csv_path.parent / 'pdf417_out')
    process_csv(csv_path, out_dir,
                dpi=args.dpi,
                barcode_mm_w=args.width_mm,
                barcode_mm_h=args.height_mm,
                margin_mm=args.margin_mm,
                overwrite=args.overwrite,
                initial_scale=args.scale,
                initial_ratio=args.ratio)

if __name__ == '__main__':
    main()
