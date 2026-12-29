"""Pauzalardan topilgan 12 gap chegarasi -> ovoz/hammasi.json. Gap chegarasi aniq, gap ichidagi soʻz vaqti harf soniga qarab taxminlangan."""
import json, re, shutil
G = [(0, 2.68), (2.85, 5.30), (5.55, 7.92), (8.24, 10.57), (10.78, 13.26), (13.52, 17.18), (17.40, 20.58), (20.85, 23.83), (24.03, 26.27), (26.50, 30.33), (30.55, 33.33), (33.61, 38.60)]
S = [g for s in json.load(open("reja.json"))["sahnalar"] for g in re.findall(r"[^.?!]+[.?!]", s["matn"])]; assert len(S) == len(G); W = []
for s, (a, b) in zip(S, G):
    w = s.split(); o = [len(x) + 1.5 + (2 if x.endswith(",") else 0) for x in w]; k = (b - a) / sum(o); t = a
    for x, v in zip(w, o): W.append({"text": x, "start": round(t, 3), "end": round(t + v * k, 3)}); t += v * k
json.dump(W, open("ovoz/hammasi.json", "w"), ensure_ascii=False); shutil.copy("ovoz/yozuv.mp3", "ovoz/hammasi.mp3")
