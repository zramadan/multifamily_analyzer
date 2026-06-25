from PIL import Image

img = Image.open("enterprise_blue_pack.png")
w, h = img.size
cols, rows = 4, 2
icon_w, icon_h = w // cols, h // rows

names = [
    "unit_rent_roll", "renovation", "financing", "results",
    "graphs", "save", "load", "export_pdf"
]

for i, name in enumerate(names):
    x = (i % cols) * icon_w
    y = (i // cols) * icon_h
    icon = img.crop((x, y, x + icon_w, y + icon_h))
    icon.save(f"assets/icons/{name}.png")
