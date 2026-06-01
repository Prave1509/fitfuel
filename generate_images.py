"""
FitFuel — Food Image Generator
Creates beautiful gradient food card images using Pillow
Run: python generate_images.py
"""

import os
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fitfuel.settings')
import django
django.setup()

from PIL import Image, ImageDraw, ImageFilter
from meals.models import Meal, Category
from django.core.files import File
import io

# ── Food image configs ────────────────────────────────────────────────────────
MEAL_CONFIGS = {
    'Boiled Eggs': {
        'emoji': '🥚',
        'colors': ('#F4D03F', '#E67E22'),   # yellow → orange
        'icon_text': 'EGGS',
        'protein': '13g',
        'tag': 'HIGH PROTEIN',
    },
    'Grilled Chicken Breast': {
        'emoji': '🍗',
        'colors': ('#E8956D', '#C0392B'),   # light orange → red
        'icon_text': 'CHICKEN',
        'protein': '31g',
        'tag': 'LEAN PROTEIN',
    },
    'Chicken Curry': {
        'emoji': '🍛',
        'colors': ('#E59866', '#A04000'),   # curry orange → dark brown
        'icon_text': 'CURRY',
        'protein': '27g',
        'tag': 'HOMEMADE',
    },
    'Oatmeal Bowl': {
        'emoji': '🥣',
        'colors': ('#A9DFBF', '#1E8449'),   # light green → dark green
        'icon_text': 'OATS',
        'protein': '12g',
        'tag': 'PRE WORKOUT',
    },
    'Egg White Omelette': {
        'emoji': '🍳',
        'colors': ('#85C1E9', '#1A5276'),   # sky blue → dark blue
        'icon_text': 'OMELETTE',
        'protein': '17g',
        'tag': 'LOW FAT',
    },
    'Grilled Fish': {
        'emoji': '🐟',
        'colors': ('#76D7C4', '#117A65'),   # teal → dark teal
        'icon_text': 'FISH',
        'protein': '26g',
        'tag': 'OMEGA-3',
    },
}

CATEGORY_CONFIGS = {
    'Eggs':          {'colors': ('#F4D03F', '#E67E22'), 'icon': '🥚'},
    'Chicken':       {'colors': ('#E8956D', '#C0392B'), 'icon': '🍗'},
    'Oats & Carbs':  {'colors': ('#A9DFBF', '#1E8449'), 'icon': '🥣'},
    'Protein Shakes':{'colors': ('#C39BD3', '#6C3483'), 'icon': '💪'},
    'Fish':          {'colors': ('#76D7C4', '#117A65'), 'icon': '🐟'},
}


def hex_to_rgb(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def create_gradient(width, height, color1, color2):
    """Create a smooth vertical gradient image."""
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)
    r1, g1, b1 = hex_to_rgb(color1)
    r2, g2, b2 = hex_to_rgb(color2)
    for y in range(height):
        t = y / height
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    return img


def add_design_elements(img, config, width=600, height=400):
    """Add decorative circles and text overlays."""
    draw = ImageDraw.Draw(img, 'RGBA')

    # Decorative circles (top right)
    circle_color = (255, 255, 255, 25)
    draw.ellipse([width-180, -80, width+80, 180], fill=circle_color)
    draw.ellipse([width-120, height-100, width+60, height+80], fill=circle_color)
    draw.ellipse([-60, height-150, 120, height+30], fill=circle_color)

    # Dark overlay at bottom for text readability
    for y in range(height):
        alpha = int(180 * max(0, (y - height * 0.45) / (height * 0.55)))
        draw.line([(0, y), (width, y)], fill=(0, 0, 0, alpha))

    return img


def draw_text_overlay(img, meal_name, protein, tag, width=600, height=400):
    """Draw text labels on the image."""
    draw = ImageDraw.Draw(img)

    # Try to use a font, fall back to default
    try:
        from PIL import ImageFont
        font_large  = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32)
        font_medium = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
        font_small  = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    except Exception:
        font_large  = ImageFont.load_default()
        font_medium = font_large
        font_small  = font_large

    # TAG badge (top left)
    badge_w = 160
    badge_h = 32
    draw.rounded_rectangle([16, 16, 16+badge_w, 16+badge_h],
                            radius=6, fill=(46, 204, 113, 200))
    draw.text((26, 20), tag, fill='white', font=font_small)

    # Protein badge (top right)
    pbadge = f'💪 {protein} protein'
    draw.rounded_rectangle([width-170, 16, width-10, 48],
                            radius=6, fill=(0, 0, 0, 160))
    draw.text((width-160, 20), f'{protein} protein', fill='#2ECC71', font=font_small)

    # Meal name (bottom)
    draw.text((20, height-75), meal_name, fill='white', font=font_large)

    # Category line
    draw.text((22, height-35), 'FitFuel · Homemade', fill=(200, 200, 200), font=font_small)

    return img


def create_meal_image(meal_name, config, width=600, height=400):
    """Create a complete meal card image."""
    color1, color2 = config['colors']

    # Base gradient
    img = create_gradient(width, height, color1, color2)

    # Add design elements
    img = add_design_elements(img, config, width, height)

    # Convert to RGBA for text drawing
    img = img.convert('RGBA')
    img = draw_text_overlay(img, meal_name,
                            config.get('protein', ''),
                            config.get('tag', 'PROTEIN MEAL'),
                            width, height)

    # Convert back to RGB for JPEG saving
    final = Image.new('RGB', img.size, (0, 0, 0))
    final.paste(img, mask=img.split()[3])

    return final


def create_category_image(category_name, config, width=400, height=300):
    """Create a category card image."""
    color1, color2 = config['colors']
    img = create_gradient(width, height, color1, color2)
    img = add_design_elements(img, config, width, height)

    img = img.convert('RGBA')
    draw = ImageDraw.Draw(img)

    try:
        from PIL import ImageFont
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
    except Exception:
        font = ImageFont.load_default()

    # Category name at bottom
    for y in range(height):
        alpha = int(160 * max(0, (y - height * 0.5) / (height * 0.5)))
        draw.line([(0, y), (width, y)], fill=(0, 0, 0, alpha))

    draw.text((20, height-55), category_name, fill='white', font=font)

    final = Image.new('RGB', img.size, (0, 0, 0))
    final.paste(img, mask=img.split()[3])
    return final


def save_image_to_model(img, filename, folder='meals'):
    """Save PIL image to Django media."""
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=92)
    buffer.seek(0)
    return File(buffer, name=filename)


# ── Main ───────────────────────────────────────────────────────────────────────
print('\n🎨 FitFuel Image Generator Starting...\n')

# Generate meal images
meals_updated = 0
for meal in Meal.objects.all():
    config = MEAL_CONFIGS.get(meal.name)
    if not config:
        # Generic config for unknown meals
        config = {
            'colors': ('#2ECC71', '#1A5276'),
            'protein': f'{meal.protein_per_100g}g',
            'tag': 'PROTEIN MEAL',
        }

    print(f'  🍽️  Generating image for: {meal.name}')
    img = create_meal_image(meal.name, config)
    filename = f"{meal.name.lower().replace(' ', '_')}.jpg"
    meal.image.save(filename, save_image_to_model(img, filename), save=True)
    meals_updated += 1

print(f'\n✅ {meals_updated} meal images generated!\n')

# Generate category images
cats_updated = 0
for cat in Category.objects.all():
    config = CATEGORY_CONFIGS.get(cat.name, {
        'colors': ('#2ECC71', '#117A65'),
        'icon': '🥗'
    })
    print(f'  📂 Generating image for category: {cat.name}')
    img = create_category_image(cat.name, config)
    filename = f"cat_{cat.name.lower().replace(' ', '_').replace('&', 'and')}.jpg"
    cat.image.save(filename, save_image_to_model(img, filename), save=True)
    cats_updated += 1

print(f'\n✅ {cats_updated} category images generated!')
print('\n🎉 All images added! Restart your server and check the website!\n')
