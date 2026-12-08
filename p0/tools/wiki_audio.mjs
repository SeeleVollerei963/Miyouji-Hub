const url = 'https://wiki.biligame.com/sr/api.php?action=parse&page=%E5%B8%8C%E5%84%BF%2F%E8%AF%AD%E9%9F%B3&prop=text&format=json';
fetch(url)
  .then(r => r.json())
  .then(j => {
    const t = j.parse?.text?.['*'] || '';
    console.log('len', t.length);
    const m = [...t.matchAll(/(https?:[^"'<> ]+\.(?:mp3|ogg|wav|m4a))/gi)].map(x => x[1]);
    console.log([...new Set(m)].slice(0, 20));
    const a = [...t.matchAll(/<(?:audio|source)[^>]+src="([^"]+)"/gi)].map(x => x[1]);
    console.log('audio tags', [...new Set(a)].slice(0, 20));
  })
  .catch(e => console.error(e.message));
