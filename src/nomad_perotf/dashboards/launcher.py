# ruff: noqa: E501  (the page below is HTML and JavaScript, wrapped for readability there)
import json

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>peroTF Analysis Tools</title>
<style>
  :root {
    --bg: #ffffff; --text: #1d1d1f; --muted: #5f6368;
    --primary: #2a4cdf; --border: #d0d4dc;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #121212; --text: #ececec; --muted: #a0a4ab;
      --primary: #7c93ff; --border: #3a3d45;
    }
  }
  html, body { height: 100%; }
  body {
    margin: 0; background: var(--bg); color: var(--text);
    font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    display: flex; flex-direction: column;
  }
  p { line-height: 1.5; color: var(--muted); }
  #message { max-width: 640px; margin: 0 auto; padding: 24px 16px; }
  #message h1 { font-size: 1.4rem; margin: 0 0 8px; }
  #bar {
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
    padding: 6px 12px; font-size: 0.85rem; color: var(--muted);
    border-bottom: 1px solid var(--border);
  }
  #bar a { color: var(--primary); font-weight: 600; text-decoration: none; }
  #frame { flex: 1; width: 100%; border: 0; min-height: 0; background: var(--bg); }
  .hidden { display: none !important; }
</style>
</head>
<body>
<div id="bar" class="hidden">
  <span id="who"></span>
  <span>
    Apps not showing? Start your Voila tool under <em>NORTH</em>, or
    <a id="newtab" target="_blank" rel="noopener">open them in a new tab</a>.
  </span>
</div>
<main id="message">
  <h1>peroTF Analysis Tools</h1>
  <p id="status">Checking your NOMAD login ...</p>
</main>
<iframe id="frame" class="hidden" title="peroTF Analysis Tools"></iframe>
<script id="config" type="application/json">__CONFIG__</script>
<script>
(function () {
  var config = JSON.parse(document.getElementById('config').textContent);
  var status = document.getElementById('status');
  var message = document.getElementById('message');
  var bar = document.getElementById('bar');
  var who = document.getElementById('who');
  var newtab = document.getElementById('newtab');
  var frame = document.getElementById('frame');

  if (!config.notebook_path) {
    status.textContent =
      'This dashboard is not configured yet: the administrator has to set notebook_path ' +
      'in the plugin options.';
    return;
  }

  // The deployment prefix (for example /nomad-oasis) is everything before /dashboards/<id>/.
  var prefix = window.location.pathname.replace(/\\/dashboards\\/[^/]+\\/?$/, '');

  fetch(prefix + '/api/v1/users/me', {credentials: 'same-origin'})
    .then(function (response) {
      if (!response.ok) { return null; }
      return response.json();
    })
    .then(function (user) {
      if (!user || !user.username) {
        status.textContent = 'Please sign in to NOMAD first, then reload this page.';
        return;
      }
      var notebook = config.notebook_path.replace(/^\\/+/, '');
      var link =
        config.north_path.replace(/\\/+$/, '') + '/user/' + encodeURIComponent(user.username) +
        '/voila/voila/render/' + notebook;
      if (window.top === window) {
        // Opened as its own tab: go straight to the apps.
        status.textContent = 'Opening the peroTF Analysis Tools ...';
        window.location.replace(link);
        return;
      }
      // Embedded in the NOMAD GUI: show the apps right here.
      who.textContent = 'Signed in as ' + user.username;
      newtab.href = link;
      frame.src = link;
      message.classList.add('hidden');
      bar.classList.remove('hidden');
      frame.classList.remove('hidden');
    })
    .catch(function () {
      status.textContent = 'Could not reach NOMAD to check your login. Reload the page.';
    });
})();
</script>
</body>
</html>
"""


def render_page(notebook_path: str, north_path: str = '/nomad-oasis/north') -> str:
    """The launcher page with the configured paths embedded as JSON.

    The values are escaped for use inside a script element, so a value containing markup
    cannot break out of it.
    """
    config = json.dumps({'notebook_path': notebook_path, 'north_path': north_path})
    config = (
        config.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    )
    return _PAGE.replace('__CONFIG__', config)


def create_app(notebook_path: str, north_path: str = '/nomad-oasis/north') -> FastAPI:
    app = FastAPI()
    page = render_page(notebook_path, north_path)

    @app.get('/', response_class=HTMLResponse)
    async def index():
        return page

    return app
