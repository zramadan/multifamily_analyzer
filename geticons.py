import os
import urllib.request

BASE = "https://raw.githubusercontent.com/google/material-design-icons/master/material-icons/outlined/svg/production/"

icons = {
    "apartment": "apartment.svg",
    "construction": "construction.svg",
    "account_balance": "account_balance.svg",
    "analytics": "analytics.svg",
    "show_chart": "show_chart.svg",
    "save": "save.svg",
    "folder_open": "folder_open.svg",
    "picture_as_pdf": "picture_as_pdf.svg",
}

os.makedirs("assets/icons", exist_ok=True)

for name, file in icons.items():
    url = BASE + file
    dest = f"assets/icons/{name}.svg"
    print(f"Downloading {name} from {url}")
    urllib.request.urlretrieve(url, dest)

print("All icons downloaded successfully.")
