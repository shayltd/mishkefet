"""Regenerate icons/ from tools/icon-source.png (512x512). Run from the repo root."""
from PIL import Image
src = Image.open('tools/icon-source.png').convert('RGB')
for n, s in [('icon-512', 512), ('icon-192', 192), ('apple-touch-icon', 180), ('icon-96', 96)]:
    src.resize((s, s), Image.LANCZOS).save(f'icons/{n}.png', optimize=True)
bg = src.crop((4, 0, 5, 512)).resize((512, 512))
bg.paste(src.resize((410, 410), Image.LANCZOS), (51, 51))
bg.save('icons/maskable-512.png', optimize=True)
print('icons ok')
