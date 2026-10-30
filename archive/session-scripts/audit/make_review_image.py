from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
root = Path('outputs')
ground = Image.open(root / 'house-ground-floor-v2.png')
upper = Image.open(root / 'house-upper-floor-v2.png')
font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 24)
small = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18)
canvas = Image.new('RGB', (1500, 1050), (246, 245, 241))
draw = ImageDraw.Draw(canvas)
def rect(x0, x1, y0, y1):
    return (round(475 + (x0 - 12.6) * 25), round(750 - (y1 - 26) * 25), round(475 + (x1 - 12.6) * 25), round(750 - (y0 - 26) * 25))
items = [
    ('POWDER ROOM', ground, rect(6, 12, 19.9, 25.8), ['Toilet direction corrected.', 'Tank at front wall; bowl faces into room.', 'Round wall-hung lavatory added.']),
    ('PRIMARY BATHROOM', upper, rect(4.1, 10.65, .9, 15.9), ['Two basins and missing bidet added.']),
    ('SHARED BATHROOM', upper, rect(14.6, 25.3, 27.8, 34.2), ['Original toilet direction retained.', 'Basin position and cabinet span corrected.', 'Shower screen moved to drawn position.'])
]
for index, (title, image, crop, lines) in enumerate(items):
    x = index * 500
    draw.text((x + 22, 25), title, font=font, fill=(32, 50, 53))
    view = image.crop(crop)
    scale = min(455 / view.width, 850 / view.height)
    view = view.resize((round(view.width * scale), round(view.height * scale)), Image.Resampling.LANCZOS)
    canvas.paste(view, (x + (500 - view.width) // 2, 85))
    y = 970 if index == 1 else 650
    for line_number, line in enumerate(lines):
        draw.text((x + 22, y + 30 * line_number), line, font=small, fill=(32, 50, 53))
    draw.text((x + 22, 1008), 'Revision 2 | Compared with A-1 / A-5', font=small, fill=(85, 95, 95))
canvas.save(root / 'bathroom-review-v2.png')
