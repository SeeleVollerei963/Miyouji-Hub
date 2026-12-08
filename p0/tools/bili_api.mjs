const ids = ['BV1ee4y1i7ys', 'av114676398559187'];
for (const id of ids) {
  const url = id.startsWith('BV')
    ? `https://api.bilibili.com/x/web-interface/view?bvid=${id}`
    : `https://api.bilibili.com/x/web-interface/view?aid=${id.slice(2)}`;
  try {
    const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0', Referer: 'https://www.bilibili.com/' } });
    const j = await r.json();
    const d = j.data;
    if (!d) { console.log(id, j.code, j.message); continue; }
    console.log(JSON.stringify({ id, bvid: d.bvid, aid: d.aid, title: d.title, desc: d.desc, pic: d.pic, owner: d.owner?.name, pubdate: d.pubdate }, null, 2));
  } catch (e) { console.log(id, e.message); }
}
