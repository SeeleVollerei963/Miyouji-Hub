import io, json
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace("    mouth = (mx - span // 8, my - 3, mx + span // 8, my + 4)",
              "    mouth = (mx - 3, my - 2, mx + 3, my + 3)")
s = s.replace("            paste(art, part(\"seele\", \"疑惑_嘴巴\"), mouth)",
              "            paste(art, part(\"seele\", \"疑惑_嘴巴\"), (mx - 3, my - 2, mx + 3, my + 2))")
s = s.replace("            paste(art, part(\"seele\", \"微笑_嘴巴\"), (mx - 4, my - 2, mx + 4, my + 2))",
              "            paste(art, part(\"seele\", \"微笑_嘴巴\"), (mx - 5, my - 1, mx + 5, my + 2))")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

a = json.load(open(r"assets/pixel/anchors.json", encoding="utf-8"))
a["seele_02"]["eye"] = [64, 74, 94, 84]
a["seele_02"]["mouth"] = [80, 86]
json.dump(a, open(r"assets/pixel/anchors.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("mouth smaller, seele_02 anchors")
