import os
import random
import requests

API_KEY     = "INSERT API KEY HERE"
API_URL     = "https://wallhaven.cc/api/v1/search"
HEADERS     = {"User-Agent": "wallhaven-batch-downloader/1.0"}

# Tag Groups.... Feel free to choose your own this is just what I was interested in. also change your group order further down if you change the groups here
TAG_GROUPS = {
    "nature": [
        "nature","landscape","forest","mountains","lake","trees",
        "clouds","Banff National Park","sunlight","snow","water",
        "rocks","long exposure","snow covered","Canada"
    ],
    "space": [
        "space","planet","Solar System","Sun","Mercury","Venus","Earth",
        "Mars","Jupiter","Saturn","Uranus","Neptune","space art"
    ],
    "computers": [
        "code","programming language","digital art","minimalism",
        "simple background","centered","Asthetic"
    ],
    "formula1": [
        "Formula 1","F1 cars","Max Verstappen","Red bull Racing",
        "racing","track"
    ]
}

DOWNLOAD_DIR         = r"Location that you want the pictures to download to"
IMAGES_PER_GROUP     = 100
GROUP_ORDER          = ["nature","space","computers","formula1"]
MAX_QUERIES_PER_GROUP= 20
MAX_PAGES_PER_QUERY  = 600

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def fetch_group_images(group_name, total):
    tags = TAG_GROUPS[group_name]
    urls = set()
    queries = 0
    count = 0
    chosen = random.sample(tags, min(4, len(tags)))

    while len(urls) < total and queries < MAX_QUERIES_PER_GROUP:
        page = 1
        while len(urls) < total and page <= MAX_PAGES_PER_QUERY:
            # reshuffle tags every 5 images collected
            if count and count % 5 == 0:
                chosen = random.sample(tags, min(4, len(tags)))
            tag_param = ",".join(tag.replace(" ", "_") for tag in chosen)
            params = {
                "apikey":    API_KEY,
                "categories":"100",
                "purity":    "100",
                "ratios":    "16x9",
                "atleast":   "1920x1080",
                "tags":      tag_param,
                "tagMode":   "any",
                "topRange":  "1y",
                "sorting":   "favorites",
                "order":     "desc",
                "page":      page
            }
            try:
                r = requests.get(API_URL, params=params, headers=HEADERS, timeout=10)
                r.raise_for_status()
                data = r.json().get("data", [])
            except:
                break
            if not data:
                break
            for item in data:
                if len(urls) >= total:
                    break
                if item["path"] not in urls:
                    urls.add(item["path"])
                    count += 1
            page += 1
        queries += 1

    return list(urls)[:total]

def download_image(url, dest):
    fn = os.path.basename(url)
    p = os.path.join(dest, fn)
    if os.path.exists(p): return
    r = requests.get(url, headers=HEADERS, stream=True, timeout=10)
    r.raise_for_status()
    with open(p, "wb") as f:
        for c in r.iter_content(8192):
            f.write(c)

def main():
    ensure_dir(DOWNLOAD_DIR)
    for group in GROUP_ORDER:
        print(f"Group '{group}': fetching {IMAGES_PER_GROUP} images…")
        urls = fetch_group_images(group, IMAGES_PER_GROUP)
        # refill shortages
        while len(urls) < IMAGES_PER_GROUP:
            needed = IMAGES_PER_GROUP - len(urls)
            more = fetch_group_images(group, needed)
            if not more:
                break
            for u in more:
                if u not in urls:
                    urls.append(u)
        print(f"  → Retrieved {len(urls)} URLs, downloading…")
        for u in urls:
            download_image(u, DOWNLOAD_DIR)
    print("All downloads complete.")

if __name__ == "__main__":
    main()
