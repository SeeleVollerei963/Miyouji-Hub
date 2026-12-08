const url = 'https://commons.moegirl.org.cn/index.php?title=File:Bh3_2019_Seele_NewYear.mp3';
fetch(url)
  .then(r => r.text())
  .then(t => {
    const m = [...t.matchAll(/https?:[^"'<> ]+\.(?:mp3|ogg)/gi)].map(x => x[0]);
    console.log([...new Set(m)].slice(0, 20));
    const a = [...t.matchAll(/href="([^"]*Bh3_2019_Seele_NewYear[^"]*)"/gi)].map(x => x[1]);
    console.log([...new Set(a)].slice(0, 20));
  })
  .catch(e => console.error(e.message));
