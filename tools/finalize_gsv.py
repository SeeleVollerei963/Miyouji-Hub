import io,json,os,subprocess
BASE=r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\assets\voice"
def dur(p):
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",p],capture_output=True,text=True)
    try: return int(float(r.stdout.strip())*1000)
    except: return 0
for role in ("elysia","seele","seele_black"):
    mp=os.path.join(BASE,role,"manifest.json")
    m=json.load(io.open(mp,encoding="utf-8"))
    n=0
    for e in m["lines"]:
        p=os.path.join(BASE,role,e["file"])
        if os.path.exists(p):
            d=dur(p); e["duration_ms"]=d; n+=1
    m["version"]=5
    json.dump(m,io.open(mp,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print(role,len(m["lines"]),n)
