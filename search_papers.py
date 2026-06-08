import urllib.request
import urllib.parse
import re
import ssl

ssl._create_default_https_context = ssl._create_unverified_context

subjects = ["语文", "数学", "英语"]

for subj in subjects:
    query = urllib.parse.quote(f"保定市 2025 四年级 {subj} 期末考试真题试卷")
    url = f"https://www.bing.com/search?q={query}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        html = resp.read().decode("utf-8", errors="ignore")
        titles = re.findall(r"<h2><a[^>]*>(.*?)</a></h2>", html)
        print(f"\n=== {subj} 搜索结果 ===")
        for i, t in enumerate(titles[:8], 1):
            clean = re.sub(r"<[^>]+>", "", t)
            print(f"{i}. {clean}")
    except Exception as e:
        print(f"{subj} 搜索失败: {e}")
