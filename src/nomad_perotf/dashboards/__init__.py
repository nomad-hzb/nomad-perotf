from nomad.config.models.plugins import DashboardEntryPoint
from pydantic import Field


class PerotfToolsDashboardEntryPoint(DashboardEntryPoint):
    """Launcher for the peroTF Voila apps.

    The dashboard is a small page served by NOMAD. It looks up the logged-in user and
    links to the App Dashboard notebook inside the user's own `voila` NORTH tool.
    """

    notebook_path: str = Field(
        '',
        description=(
            'Path of the App Dashboard notebook inside the voila NORTH tool, e.g. '
            '"projects/<project id>/Voila-Apps-V2/apps/App_dashboard/'
            'app_dashboard.ipynb" (NOMAD 2.0.2; "uploads/<name>-<id>/..." before). '
            'Set it in the plugin options of the deployment. '
            'While it is empty the dashboard only says it is not configured.'
        ),
    )

    north_path: str = Field(
        '/nomad-oasis/north',
        description=(
            'Public path of the NORTH hub on the deployment. The default is the one '
            'the '
            'App Dashboard (Voila-Apps-V2, NORTH_ENDPOINT) uses.'
        ),
    )

    def load(self):
        from nomad_perotf.dashboards.launcher import create_app

        return create_app(self.notebook_path, self.north_path)


perotf_analysis_tools = PerotfToolsDashboardEntryPoint(
    name='peroTF Analysis Tools',
    description=(
        'Opens the peroTF analysis apps (JV, MPPT, EQE, XRD, ...) from the Voila '
        'tool of your own NOMAD account.'
    ),
    id_url_safe='perotf-tools',
    # 'embedded' shows the apps inside the Dashboards page, 'tab' opens a new tab.
    # Embedding needs NORTH pages that may be framed (deployment nginx) and a browser
    # that lets the nomad-lab.eu login run in a frame; else the page links to a new tab.
    # Set `launch_modes: ["tab"]` in the plugin options to offer only the new tab.
    launch_modes=['embedded', 'tab'],
)
