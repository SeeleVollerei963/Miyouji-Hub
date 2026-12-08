const url = 'https://www.bilibili.com/video/BV1ee4y1i7ys';
fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' } })
  .then(r => r.text())
  .then(t => {
    console.log('len', t.length);
    const title = (t.match(/<title>(.*?)<\/title>/s) || [])[1];
    console.log('TITLE', title);
    const desc = (t.match(/<meta name="description" content="(.*?)"/s) || [])[1];
    console.log('DESC', desc && desc.slice(0, 1000));
    const cover = (t.match(/<meta property="og:image" content="(.*?)"/s) || [])[1];
    console.log('COVER', cover);
  })
  .catch(e => console.error(e.message));
