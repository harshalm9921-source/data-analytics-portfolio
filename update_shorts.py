"""Refresh shorts.json (newest first: [videoId, title, group, series]) from the Gita+ public Shorts playlist."""
import json, re, subprocess, sys, os

PLAYLIST = "https://www.youtube.com/playlist?list=UUSHKF18ZdDwVQ3ggKTusiNeeQ"
RULES = [  # first match wins
    ("Shani", r"शनि|shani"),
    ("Hanuman", r"हनुमान|बालाजी|बजरंग|मकरध्वज|hanuman|balaji|bajrang"),
    ("Ganesh", r"गणेश|गणपति|ganesh|ganpati|sankashti"),
    ("Krishna", r"कृष्ण|खाटू|krishna|khatu|\bgita\b(?!\+)"),
    ("Vishnu", r"विष्णु|मत्स्य|कूर्म|कछुए|वराह|नरसिंह|परशुराम|कल्कि|हरिहर|नारद|vishnu|matsya|kurma|varaha|narsingh|parshuram|kalki|harihar|narad"),
    ("Devi", r"देवी|माता|माँ |शक्तिपीठ|काली|दुर्गा|devi|mata|shakti|kali|durga|kamakhya|kalighat"),
    ("Shiva", r"शिव|महादेव|ज्योतिर्लिंग|महाकाल|भैरव|मार्कंडेय|कैलाश|सोमनाथ|केदारनाथ|काशी|ओंकारेश्वर|भीमाशंकर|नागेश्वर|त्र्यंबकेश्वर|घृष्णेश्वर|मल्लिकार्जुन|बैद्यनाथ|रामेश्वरम|shiva|mahadev|jyotirlinga|mahakal|bhairav|markandeya|kailash|somnath|kedarnath|kashi|omkareshwar|rameshwaram"),
    ("Ram", r"राम|रावण|रामायण|विभीषण|शबरी|ram|ravan|ramayan|vibhishan|shabari|kakbhushundi"),
]
SERIES = [
    ("jyotirlinga", r"ज्योतिर्लिंग|jyotirlinga"),
    ("chiranjeevi", r"चिरंजीवी|chiranjeevi"),
    ("shaktipeeth", r"शक्ति ?पीठ|shakti ?peeth"),
    ("avatar", r"अवतार|avatar"),
]
def series(title):
    return next((s for s, rx in SERIES if re.search(rx, title, re.I)), "")

def original_title(vid, fallback):
    """The playlist page auto-translates titles; oEmbed returns the one the channel wrote."""
    r = subprocess.run(["curl", "-sf", "-m", "20", f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/shorts/{vid}"],
                       capture_output=True, text=True)
    title = json.loads(r.stdout)["title"] if r.returncode == 0 else fallback
    return re.sub(r"\s*\|?\s*#shorts$", "", title, flags=re.I)

def group(title):
    for g, rx in RULES:
        if re.search(rx, title, re.I): return g
    return "Other"

def fetch():
    html = subprocess.run(["curl", "-s", "-m", "30", "-A", "Mozilla/5.0", "-H", "Accept-Language: en", PLAYLIST],
                          capture_output=True, text=True, check=True).stdout
    data = json.loads(re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S).group(1))
    out = []
    def walk(o):
        if isinstance(o, dict):
            if "shortsLockupViewModel" in o:
                v = o["shortsLockupViewModel"]
                vid = v.get("onTap", {}).get("innertubeCommand", {}).get("reelWatchEndpoint", {}).get("videoId")
                t = v.get("overlayMetadata", {}).get("primaryText", {}).get("content", "")
                if vid: out.append((vid, t))
            for x in o.values(): walk(x)
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(data)
    return out

if __name__ == "__main__":
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shorts.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
    known = {v[0]: v for v in old}
    live = fetch()
    assert live, "playlist returned no Shorts; refusing to overwrite"
    new = []
    for vid, t in live:
        if vid not in known:
            t = original_title(vid, t)
            new.append([vid, t, group(t), series(t)])
    merged = new + old
    json.dump(merged, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"added {len(new)}:", *[f"{g} | {t}" for _, t, g, _s in new], sep="\n  ")
