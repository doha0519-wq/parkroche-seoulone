// GitHub Pages처럼 html/css/js/xml을 gzip으로 보내는 테스트 서버
const http=require('http'),fs=require('fs'),path=require('path'),zlib=require('zlib');const R=process.argv[2];
const T={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript','.jpg':'image/jpeg','.png':'image/png','.mp4':'video/mp4','.woff2':'font/woff2','.xml':'application/xml','.txt':'text/plain','.svg':'image/svg+xml'};
http.createServer((q,s)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(R,p);
 fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);return s.end()}const x=path.extname(f);const h={'Content-Type':T[x]||'application/octet-stream'};
 if(/\.(html|css|js|xml|txt|svg)$/.test(x)&&/gzip/.test(q.headers['accept-encoding']||'')){d=zlib.gzipSync(d);h['Content-Encoding']='gzip'}s.writeHead(200,h);s.end(d)})}).listen(8766,'127.0.0.1');
