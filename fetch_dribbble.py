import urllib.request
import json
import re

url = "https://dribbble.com/shots/9714062-Light-animated-background"
req = urllib.request.Request(
    url,
    headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
)

try:
    with urllib.request.urlopen(req) as resp:
        content = resp.read().decode('utf-8', errors='ignore')
        print("Page fetched successfully. Length:", len(content))
        
        # Search for mp4 or webm
        vids = re.findall(r'https://[^\s"\'<>]+\.(?:mp4|webm)', content)
        print("Videos:", vids)
        
        # Search for video tags or data-video
        video_tags = re.findall(r'<video[^>]+>', content)
        print("Video tags:", video_tags)

        # Search for attachments or player data
        player = re.findall(r'https://cdn\.dribbble\.com/users/[^\s"\'<>]+', content)
        print("CDN matches:", len(player))
        for p in set(player):
            if any(ext in p for ext in ['.mp4', '.webm', '.gif', 'video']):
                print("Match:", p)

except Exception as e:
    print("Error:", e)
