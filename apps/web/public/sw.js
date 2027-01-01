// Only handle page navigation. Never store authenticated pages, files or API responses.
self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.mode !== 'navigate' || request.method !== 'GET') return;
  event.respondWith(fetch(request).catch(() => new Response(
    `<!doctype html><html lang="vi"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Knowledge Hub</title>
    <style>body{font:16px system-ui;text-align:center;margin:20vh 16px}h1,a{color:#5f42e7}</style>
    <h1>Knowledge Hub</h1><p>Bạn đang ngoại tuyến. Hãy kiểm tra kết nối mạng.</p>
    <a href="">Thử lại</a></html>`,
    { headers: { 'Content-Type': 'text/html; charset=utf-8' } },
  )));
});
