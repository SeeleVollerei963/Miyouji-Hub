const url = 'https://commons.moegirl.org.cn/api.php?action=query&list=search&srsearch=Seele&srnamespace=6&srlimit=50&format=json';
fetch(url)
  .then(r => r.json())
  .then(j => console.log(JSON.stringify(j.query?.search?.map(x => x.title), null, 2)))
  .catch(e => console.error(e.message));
