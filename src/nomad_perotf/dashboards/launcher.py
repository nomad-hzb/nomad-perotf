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
    --primary: #2a4cdf; --on-primary: #ffffff; --border: #d0d4dc;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #121212; --text: #ececec; --muted: #a0a4ab;
      --primary: #7c93ff; --on-primary: #101530; --border: #3a3d45;
    }
  }
  body {
    margin: 0; padding: 24px 16px; background: var(--bg); color: var(--text);
    font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  }
  main { max-width: 640px; margin: 0 auto; }
  h1 { font-size: 1.4rem; margin: 0 0 8px; }
  p { line-height: 1.5; color: var(--muted); }
  a.button {
    display: inline-block; background: var(--primary); color: var(--on-primary);
    padding: 10px 18px; border-radius: 6px; text-decoration: none; font-weight: 600;
  }
  .hidden { display: none !important; }
</style>
</head>
<body>
<main>
  <h1>peroTF Analysis Tools</h1>
  <p id="status">Checking your NOMAD login ...</p>
  <a id="open" class="button hidden" target="_blank" rel="noopener">
    Open the peroTF Analysis Tools
  </a>
  <p>
    The first start of your Voila tool can take a minute. If the page does not open, start the
    tool once under <em>NORTH</em> in the left menu and try again.
  </p>
</main>
<script id="config" type="application/json">__CONFIG__</script>
<script>
(function () {
  var config = JSON.parse(document.getElementById('config').textContent);
  var status = document.getElementById('status');
  var button = document.getElementById('open');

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
        // Opened as its own tab (the dashboard's only launch mode): go straight to the apps.
        status.textContent = 'Opening the peroTF Analysis Tools ...';
        window.location.replace(link);
        return;
      }
      // Shown inside another page: the browser blocks Voila there, so offer a plain link.
      button.href = link;
      status.textContent = 'Signed in as ' + user.username + '.';
      button.classList.remove('hidden');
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
