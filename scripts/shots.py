# cspell:ignore LANCZOS getbbox
# Crops the home page's pictures from Little Faker's 1.2 App Store screenshots, and makes
# og.jpg, for each of the site's languages from that language's shots. Each crop hugs the
# menu or window. What is left around it is the wallpaper, one flat color that the page's
# CSS matches (--desktop), so a picture has no edge. Lossless, or the color would shift.
#
#   mise run shots   # reads the shots from ~/Developer/LittleFaker, writes static/screenshots/
import io
import pathlib
import subprocess

from PIL import Image, ImageChops

REPO = pathlib.Path.home() / "Developer/LittleFaker"
REF = "1.2.0"  # the release the page describes; LittleFaker's Assets/Screenshots/<locale>/
OUT = pathlib.Path(__file__).resolve().parent.parent / "static"
DESKTOP = (104, 103, 175)  # the wallpaper, --desktop in assets/style.css
PAD = 64  # wallpaper added on the right, in screenshot pixels
MENU_BAR = 60  # its height, in screenshot pixels

# The site's languages and their App Store screenshot folders. English keeps the plain
# names, contact.webp and og.jpg; the others are contact.de.webp, og.de.jpg and so on.
LANGUAGES = {"en": "en-US", "de": "de-DE", "fr": "fr-FR", "ja": "ja", "zh-hans": "zh-Hans"}


def shot(locale, name):
    path = f"{REF}:Assets/Screenshots/{locale}/{name}.png"
    png = subprocess.run(["git", "-C", str(REPO), "show", path], capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB")
    padded = Image.new("RGB", (im.width + PAD, im.height), DESKTOP)
    padded.paste(im, (0, 0))
    return padded


def bounds(im, top=0):
    """What isn't wallpaper, shadows included."""
    below = im.crop((0, top, im.width, im.height))
    left, upper, right, lower = ImageChops.difference(below, Image.new("RGB", below.size, DESKTOP)).getbbox()
    return left, upper + top, right, lower + top


def save(im, name):
    im.save(OUT / name, lossless=True, method=6)
    print(f"wrote static/{name} {im.width}x{im.height}")


def main():
    (OUT / "screenshots").mkdir(parents=True, exist_ok=True)
    for lang, locale in LANGUAGES.items():
        suffix = "" if lang == "en" else f".{lang}"
        contact = shot(locale, "3-contact")
        for name, im in (("contact", contact), ("sentences", shot(locale, "2-sentences"))):
            left, _, _, bottom = bounds(im, MENU_BAR)
            save(im.crop((left, 0, bounds(im)[2], bottom)), f"screenshots/{name}{suffix}.webp")
        settings = shot(locale, "4-settings")
        save(settings.crop(bounds(settings, MENU_BAR)), f"screenshots/settings{suffix}.webp")
        # Open Graph: Contact's right side, where the menus are, at 1200x630.
        og = contact.crop((1040, 0, 2624, 832)).resize((1200, 630), Image.LANCZOS)
        og.save(OUT / f"og{suffix}.jpg", quality=84, optimize=True)
        print(f"wrote static/og{suffix}.jpg")


main()
