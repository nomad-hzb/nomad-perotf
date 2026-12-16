import json
import re

from nomad_perotf.dashboards import (
    PerotfToolsDashboardEntryPoint,
    perotf_analysis_tools,
)
from nomad_perotf.dashboards.launcher import render_page

NOTEBOOK = 'uploads/abc/Voila-Apps-V2/apps/App_dashboard/app_dashboard.ipynb'


def _config_of(page: str) -> dict:
    match = re.search(r'id="config" type="application/json">(.*?)</script>', page, re.S)
    assert match
    return json.loads(match.group(1))


def test_entry_point_is_a_dashboard_without_notebook_by_default():
    assert perotf_analysis_tools.entry_point_type == 'dashboard'
    assert perotf_analysis_tools.id_url_safe == 'perotf-tools'
    assert perotf_analysis_tools.notebook_path == ''
    assert perotf_analysis_tools.launch_modes == ['tab']
    # the GUI only receives the base fields
    assert 'notebook_path' not in perotf_analysis_tools.dict_safe()


def test_configured_paths_reach_the_page():
    entry_point = PerotfToolsDashboardEntryPoint(
        name='peroTF Analysis Tools',
        id_url_safe='perotf-tools',
        notebook_path=NOTEBOOK,
        north_path='/backend/north',
    )
    config = _config_of(render_page(entry_point.notebook_path, entry_point.north_path))
    assert config == {'notebook_path': NOTEBOOK, 'north_path': '/backend/north'}


def test_markup_in_a_setting_cannot_leave_the_script_element():
    page = render_page('</script><script>alert(1)</script>')
    assert '</script><script>alert' not in page
    assert _config_of(page)['notebook_path'] == '</script><script>alert(1)</script>'


def test_load_returns_an_app_with_one_route():
    app = perotf_analysis_tools.load()
    assert '/' in {route.path for route in app.routes}


def test_page_redirects_when_opened_as_a_tab_and_offers_a_link_otherwise():
    page = render_page(NOTEBOOK)
    # opened as its own tab (not inside another page) it goes straight to the apps
    assert 'window.top === window' in page
    assert 'window.location.replace(link)' in page
    # shown inside another page the browser blocks Voila, so there is only a plain link
    assert '<iframe' not in page
    assert 'id="open"' in page
