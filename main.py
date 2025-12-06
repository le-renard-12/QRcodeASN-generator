#!/usr/bin/env python3

import qrcode
from PIL import Image, ImageDraw, ImageFont

# ================= CONFIG =================

PREFIX = "ASN"
START_NUM = 1       # ASN000001 → ASN000025
HIDE_NUMBERS = False
HIDE_OUTLINE = True


ROWS = 5
COLS = 5

TOTAL = ROWS * COLS

STICKER_W_MM = 15
STICKER_H_MM = 20 
CORNER_RADIUS_MM = 2

QR_SIZE_MM = 12
TOP_PADDING_MM = 1.5
BOTTOM_PADDING_MM = 4
FONT_SIZE_POINTS = 70

SHEET_MARGIN_MM = 1

SPACING_X_MM = 2
SPACING_Y_MM = 3

DPI = 662
OUT_FILE = "result/qr_sticker_sheet_rounded.png"

# ==========================================

MM_PER_INCH = 25.4

def mm_to_px(mm):
    return int(round(mm / MM_PER_INCH * DPI))


# Convert to pixels
sticker_w = mm_to_px(STICKER_W_MM)
sticker_h = mm_to_px(STICKER_H_MM)
corner_radius = mm_to_px(CORNER_RADIUS_MM)

qr_px = mm_to_px(QR_SIZE_MM)
padding_top = mm_to_px(TOP_PADDING_MM)

spacing_x_px = mm_to_px(SPACING_X_MM)
spacing_y_px = mm_to_px(SPACING_Y_MM)

# Sheet size
img_width = COLS * sticker_w + (COLS - 1) * spacing_x_px + 2 * mm_to_px(SHEET_MARGIN_MM)
img_height = ROWS * sticker_h + (ROWS - 1) * spacing_y_px + 2 * mm_to_px(SHEET_MARGIN_MM)

print(f"Generating {TOTAL} stickers ({ROWS} × {COLS}) on a {img_width} × {img_height} px sheet...")

sheet = Image.new("RGB", (img_width, img_height), "white")
draw = ImageDraw.Draw(sheet)

# Try a clean default font
try:
    font = ImageFont.truetype("arial.ttf")
except:
    font = ImageFont.load_default(FONT_SIZE_POINTS)

print(f"using font: {font}")


# Function for rounded rectangle
def rounded_rect(draw, xy, radius, fill="white", outline="black", width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


# Generate sequential QR codes
for i in range(TOTAL):
    row = i // COLS
    col = i % COLS

    number = START_NUM + i
    data = f"{PREFIX}{number:06d}"

    # Position
    x_start = col * (sticker_w + spacing_x_px) + mm_to_px(SHEET_MARGIN_MM)
    y_start = row * (sticker_h + spacing_y_px) + mm_to_px(SHEET_MARGIN_MM)

    # Sticker (rounded)
    if not HIDE_OUTLINE:
        rounded_rect(
            draw,
            [x_start, y_start, x_start + sticker_w, y_start + sticker_h],
            corner_radius,
            fill="white",
            outline="black",
            width=1
        )

    # Generate QR for this sticker
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=1
    )
    qr.add_data(data)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    qr_img = qr_img.resize((qr_px, qr_px))

    # Place QR (centered, padded from top)
    qr_x = x_start + (sticker_w - qr_px) // 2
    qr_y = y_start + padding_top
    sheet.paste(qr_img, (qr_x, qr_y))

    # Add number at bottom
    text = data[3:]

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    text_x = x_start + (sticker_w - text_w) // 2
    text_y = y_start + sticker_h - text_h - BOTTOM_PADDING_MM * DPI // MM_PER_INCH

    draw.text((text_x, text_y), text, fill="black", font=font)



# Save final image
sheet.save(OUT_FILE, dpi=(DPI, DPI))

print(f"\n✅ Saved: {OUT_FILE}")
print(f"Image size: {img_width} × {img_height} px")
print(f"Physical size: {img_width/DPI*MM_PER_INCH:.2f} mm × {img_height/DPI*MM_PER_INCH:.2f} mm")
print("QR codes: ASN000001 → ASN000025")
