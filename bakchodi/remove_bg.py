import argparse
from pathlib import Path
from PIL import Image
import io

# Try optional dependencies
try:
    from rembg import remove as rembg_remove
    REMBG_AVAILABLE = True
except Exception:
    REMBG_AVAILABLE = False

# Try OpenCV for GrabCut fallback
try:
    import cv2
    import numpy as np
    GRABCUT_AVAILABLE = True
except Exception:
    GRABCUT_AVAILABLE = False

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF_AVAILABLE = True
except Exception:
    HEIF_AVAILABLE = False

SUPPORTED_EXTS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', '.heic', '.heif'}

def remove_bg_with_rembg(input_path: Path):
    with open(input_path, 'rb') as f:
        data = f.read()
    out_bytes = rembg_remove(data)
    return Image.open(io.BytesIO(out_bytes)).convert('RGBA')

def remove_bg_fallback(input_path: Path, thresh=60):
    # simple color-key removal: sample corners average as background color
    with Image.open(input_path) as im:
        im = im.convert('RGBA')
        px = im.load()
        w, h = im.size

        # sample 4 corners and average
        samples = [px[0,0], px[w-1,0], px[0,h-1], px[w-1,h-1]]
        avg = tuple(sum(c[i] for c in samples)//len(samples) for i in range(3))

        bg_r, bg_g, bg_b = avg
        def close_enough(r,g,b):
            return (r - bg_r)**2 + (g - bg_g)**2 + (b - bg_b)**2 <= thresh*thresh

        # build new pixels
        new = []
        for y in range(h):
            for x in range(w):
                r,g,b,a = px[x,y]
                if close_enough(r,g,b):
                    new.append((r,g,b,0))
                else:
                    new.append((r,g,b,a))
        out = Image.new('RGBA', (w,h))
        out.putdata(new)
        return out

def remove_bg_grabcut(input_path: Path, iter_count=5):
    # Use OpenCV GrabCut to extract foreground mask
    # returns PIL RGBA image
    img = cv2.imdecode(np.fromfile(str(input_path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError("OpenCV failed to read image")
    orig = img.copy()
    h, w = img.shape[:2]

    # create initial mask: mark border pixels as sure background
    mask = np.full((h, w), cv2.GC_PR_FGD, dtype=np.uint8)

    # mark a thin border as sure background
    border = max(5, int(min(h, w) * 0.02))
    mask[:border, :] = cv2.GC_BGD
    mask[-border:, :] = cv2.GC_BGD
    mask[:, :border] = cv2.GC_BGD
    mask[:, -border:] = cv2.GC_BGD

    # sample corners to find probable background color and mark close pixels as sure background
    corners = [
        orig[0:border, 0:border],
        orig[0:border, w-border:w],
        orig[h-border:h, 0:border],
        orig[h-border:h, w-border:w]
    ]
    # compute mean color of corners
    if corners:
        corner_pixels = np.vstack([c.reshape(-1,3) for c in corners if c.size])
        mean_bgr = corner_pixels.mean(axis=0)
        # mark pixels close to mean color as background
        diff = np.linalg.norm(orig - mean_bgr.reshape(1,1,3), axis=2)
        thresh = 30  # color distance threshold
        mask[diff < thresh] = cv2.GC_BGD

    bgdModel = np.zeros((1,65), np.float64)
    fgdModel = np.zeros((1,65), np.float64)

    # run grabCut with mask
    cv2.grabCut(orig, mask, None, bgdModel, fgdModel, iter_count, cv2.GC_INIT_WITH_MASK)

    # final mask: foreground pixels
    fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype('uint8')

    # create RGBA output: copy orig BGR -> RGB, set alpha by mask
    rgb = cv2.cvtColor(orig, cv2.COLOR_BGR2RGB)
    rgba = np.dstack((rgb, fg_mask))
    pil_img = Image.fromarray(rgba, mode='RGBA')
    return pil_img

def process_file(path: Path, out_dir: Path, use_rembg=True, fallback_thresh=60, 
                out_format='png', replace_bg=None, quality=90, overwrite=False,
                width=None, height=None, keep_ratio=True, use_grabcut=False):
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTS:
        print(f"Skipping (unsupported): {path}")
        return
    if ext in {'.heic', '.heif'} and not HEIF_AVAILABLE:
        print(f"Skipping (HEIC/HEIF requires pillow-heif): {path}")
        return

    try:
        # Choose method: rembg > grabcut (if requested and available) > color-key fallback
        if use_rembg and REMBG_AVAILABLE:
            out_img = remove_bg_with_rembg(path)
        elif use_grabcut and GRABCUT_AVAILABLE:
            out_img = remove_bg_grabcut(path)
        else:
            out_img = remove_bg_fallback(path, thresh=fallback_thresh)

        # Scale image if dimensions provided
        if width or height:
            orig_width, orig_height = out_img.size
            if keep_ratio:
                # Calculate missing dimension while maintaining aspect ratio
                if width and not height:
                    height = int(orig_height * (width / orig_width))
                elif height and not width:
                    width = int(orig_width * (height / orig_height))
                elif width and height:
                    # Use smallest scaling factor to fit within bounds
                    ratio = min(width / orig_width, height / orig_height)
                    width = int(orig_width * ratio)
                    height = int(orig_height * ratio)
            else:
                # Use specified dimensions or keep original if not specified
                width = width or orig_width
                height = height or orig_height
            
            out_img = out_img.resize((width, height), Image.Resampling.LANCZOS)

        # replace transparent background with solid color if requested
        if replace_bg:
            replace_color = tuple(int(replace_bg[i:i+2], 16) for i in (0,2,4))
            bg = Image.new('RGBA', out_img.size, replace_color + (255,))
            bg.paste(out_img, mask=out_img.split()[3])  # use alpha as mask
            out_img = bg.convert('RGB')
        else:
            # keep alpha -> ensure RGBA for PNG, for WEBP allow RGBA too
            out_img = out_img.convert('RGBA')

        out_dir.mkdir(parents=True, exist_ok=True)
        out_name = path.stem + ('.' + out_format.lower())
        out_path = out_dir / out_name

        if out_path.exists() and not overwrite:
            print(f"Skipping (exists): {out_path}")
            return

        save_kwargs = {}
        if out_format.lower() in ('webp',):
            save_kwargs['quality'] = int(quality)
        out_img.save(out_path, out_format.upper(), **save_kwargs)
        print(f"Saved: {out_path}")
    except Exception as e:
        print(f"Failed {path}: {e}")

def process_path(input_path: Path, out_dir: Path, **kwargs):
    if input_path.is_file():
        process_file(input_path, out_dir, **kwargs)
    elif input_path.is_dir():
        for p in sorted(input_path.iterdir()):
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS:
                process_file(p, out_dir, **kwargs)
    else:
        print(f"Invalid input: {input_path}")

def parse_args():
    p = argparse.ArgumentParser(description='Remove background from images (no rotation).')
    p.add_argument('input', help='Input file or directory')
    p.add_argument('-o','--output', default=None, help='Output directory (default: input parent or create "nobg")')
    p.add_argument('--no-rembg', action='store_true', help='Do not use rembg even if available (use fallback)')
    p.add_argument('--use-grabcut', action='store_true', help='Use OpenCV GrabCut as fallback (better than color-key).')
    p.add_argument('--threshold', type=int, default=60, help='Fallback color-key threshold (0-255)')
    p.add_argument('--format', default='png', choices=['png','webp'], help='Output format (png keeps alpha by default)')
    p.add_argument('--replace-bg', default=None, help='Replace transparent background with hex RGB (e.g. FF0000) instead of keeping transparency')
    p.add_argument('-q','--quality', type=int, default=90, help='Quality for webp output')
    p.add_argument('--overwrite', action='store_true', help='Overwrite existing outputs')
    p.add_argument('--width', type=int, help='Output width in pixels')
    p.add_argument('--height', type=int, help='Output height in pixels')
    p.add_argument('--no-keep-ratio', action='store_true', 
                  help='Do not maintain aspect ratio when scaling')
    return p.parse_args()

def main():
    args = parse_args()
    inp = Path(args.input).expanduser().resolve()
    if args.output:
        out_dir = Path(args.output).expanduser().resolve()
    else:
        out_dir = inp.parent if inp.is_file() else (inp / 'nobg')

    use_rembg = not args.no_rembg
    if use_rembg and not REMBG_AVAILABLE:
        print("rembg not installed; falling back to other methods.")
        use_rembg = False

    use_grabcut = args.use_grabcut and GRABCUT_AVAILABLE
    if args.use_grabcut and not GRABCUT_AVAILABLE:
        print("OpenCV not available; --use-grabcut ignored (install opencv-python).")

    process_path(inp, out_dir,
                 use_rembg=use_rembg,
                 fallback_thresh=args.threshold,
                 out_format=args.format,
                 replace_bg=(args.replace_bg and args.replace_bg.strip().lstrip('#')) or None,
                 quality=args.quality,
                 overwrite=args.overwrite,
                 width=args.width,
                 height=args.height,
                 keep_ratio=not args.no_keep_ratio,
                 use_grabcut=use_grabcut)

if __name__ == '__main__':
    main()
