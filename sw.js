// Service Worker — 离线缓存
const CACHE = 'galgame-v1';
const ASSETS = [
  '/galgame/',
  '/galgame/index.html',
  // 立绘
  '/galgame/portraits/张聃轩.png',
  '/galgame/portraits/聿景鹭.png',
  '/galgame/portraits/高梦抒.png',
  '/galgame/portraits/郭梓成.png',
  '/galgame/portraits/任家熠.png',
  '/galgame/portraits/秦破军.png',
  '/galgame/portraits/陈浩.png',
  '/galgame/portraits/数学老师.png',
  '/galgame/portraits/暗影议员A.png',
  '/galgame/portraits/暗影议员B.png',
  '/galgame/portraits/暗影议员C.png',
  '/galgame/portraits/暗影议长.png',
  // 背景
  '/galgame/bg/classroom.jpg',
  '/galgame/bg/corridor.jpg',
  '/galgame/bg/rooftop.jpg',
  '/galgame/bg/office.jpg',
  '/galgame/bg/underground.jpg',
  '/galgame/bg/infirmary.jpg',
  '/galgame/bg/library.jpg',
  '/galgame/bg/sky_vortex.jpg',
  '/galgame/bg/city_view.jpg',
  // CG
  '/galgame/cg/cg1_awakening.mp4',
  '/galgame/cg/cg2_sky_omen.mp4',
  '/galgame/cg/cg3_ice_wall.mp4',
  '/galgame/cg/cg4_rooftop_watcher.mp4',
  '/galgame/cg/cg5_rift_visitor.mp4',
  '/galgame/cg/cg6_starlight_invitation.mp4',
  // 配音
  '/galgame/voice/v001.mp3', '/galgame/voice/v002.mp3', '/galgame/voice/v003.mp3',
  '/galgame/voice/v004.mp3', '/galgame/voice/v005.mp3', '/galgame/voice/v006.mp3',
  '/galgame/voice/v007.mp3', '/galgame/voice/v008.mp3', '/galgame/voice/v009.mp3',
  '/galgame/voice/v010.mp3', '/galgame/voice/v011.mp3', '/galgame/voice/v012.mp3',
  '/galgame/voice/v013.mp3', '/galgame/voice/v014.mp3', '/galgame/voice/v015.mp3',
  '/galgame/voice/v016.mp3', '/galgame/voice/v017.mp3', '/galgame/voice/v018.mp3',
  '/galgame/voice/v019.mp3', '/galgame/voice/v020.mp3', '/galgame/voice/v021.mp3',
  '/galgame/voice/v022.mp3', '/galgame/voice/v023.mp3', '/galgame/voice/v024.mp3',
  '/galgame/voice/v025.mp3', '/galgame/voice/v026.mp3', '/galgame/voice/v027.mp3',
  '/galgame/voice/v028.mp3', '/galgame/voice/v029.mp3', '/galgame/voice/v030.mp3',
  '/galgame/voice/v031.mp3', '/galgame/voice/v032.mp3', '/galgame/voice/v033.mp3',
  '/galgame/voice/v034.mp3', '/galgame/voice/v035.mp3', '/galgame/voice/v036.mp3',
  '/galgame/voice/v037.mp3', '/galgame/voice/v038.mp3', '/galgame/voice/v039.mp3',
  '/galgame/voice/v040.mp3', '/galgame/voice/v041.mp3', '/galgame/voice/v042.mp3',
  '/galgame/voice/v043.mp3', '/galgame/voice/v044.mp3', '/galgame/voice/v045.mp3',
  '/galgame/voice/v046.mp3', '/galgame/voice/v047.mp3', '/galgame/voice/v048.mp3',
  '/galgame/voice/v049.mp3', '/galgame/voice/v050.mp3', '/galgame/voice/v051.mp3',
  '/galgame/voice/v052.mp3', '/galgame/voice/v053.mp3',
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE).then(c => c.addAll(ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('fetch', e => {
  e.respondWith(
    caches.match(e.request).then(r => r || fetch(e.request))
  );
});
