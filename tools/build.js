// src/game.html 과 web/ 폴더를 GitHub Pages에 올릴 완성된 웹페이지(dist/)로 만듭니다.
// 사용법: node tools/build.js
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const dist = path.join(root, 'dist');
fs.rmSync(dist, { recursive: true, force: true });
fs.mkdirSync(dist, { recursive: true });

const game = fs.readFileSync(path.join(root, 'src', 'game.html'), 'utf8');
const buildId = new Date().toISOString().replace(/[-:.TZ]/g, '').slice(0, 14);

const html = `<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">
<meta name="theme-color" content="#f6f1e7">
<title>멍냥키우기</title>
<link rel="manifest" href="manifest.json">
<link rel="icon" href="icon.svg">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="멍냥키우기">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}[hidden]{display:none!important}</style>
</head>
<body>
<script>window.__BUILD_ID='${buildId}';</script>
${game}
<script>
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js?b=${buildId}').catch(function () {});
}
</script>
</body>
</html>
`;
fs.writeFileSync(path.join(dist, 'index.html'), html);
fs.writeFileSync(path.join(dist, 'version.json'), JSON.stringify({ build: buildId }));

// web/ 아래 파일을 모두 복사 (sw.js 는 빌드 번호를 넣어서)
fs.cpSync(path.join(root, 'web'), dist, { recursive: true });
const sw = fs.readFileSync(path.join(root, 'web', 'sw.js'), 'utf8').replace('__BUILD_ID__', buildId);
fs.writeFileSync(path.join(dist, 'sw.js'), sw);
fs.writeFileSync(path.join(dist, '.nojekyll'), '');
// web/art 에 넣은 캐릭터 그림 목록을 만들어 게임이 알 수 있게 합니다 (예: D01_idle.png → "D01_idle")
const artDir = path.join(root, 'web', 'art');
const arts = fs.existsSync(artDir) ? fs.readdirSync(artDir).filter(f => /^[A-Z]+\d*_(idle|work|rest|happy)\.png$/.test(f)).map(f => f.slice(0, -4)).sort() : [];
fs.mkdirSync(path.join(dist, 'art'), { recursive: true });
fs.writeFileSync(path.join(dist, 'art', 'list.json'), JSON.stringify(arts));
console.log('캐릭터 그림:', arts.length + '장');
console.log('빌드 완료:', buildId);
