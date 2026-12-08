const url = 'https://fish.audio/zh-CN/m/f6c9f374febf4713a1432e742e506585/';
fetch(url)
  .then(r => r.text())
  .then(t => {
    const m = [...t.matchAll(/https?:[^"'<> ]+\.(?:mp3|wav|ogg|m4a)/gi)].map(x => x[0]);
    console.log([...new Set(m)].slice(0, 30));
    console.log('len', t.length);
  })
  .catch(e => console.error(e.message));
