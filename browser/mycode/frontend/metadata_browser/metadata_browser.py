"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: July 2025
Editor(s): Petri Kannisto
"""

import flask
import flask_login
import logging

import mycode.tools.constants
import mycode.tools.error_handling


__my_logger = logging.getLogger(mycode.tools.constants.DEFAULT_LOGGER_NAME)

metadata_browser_bp = flask.Blueprint('metadata_browser_bp', __name__, template_folder='../' )


@metadata_browser_bp.route('browser', methods=['GET'])
@flask_login.login_required
def metadata_browser():

    __my_logger.debug("Page called: metadata_browser")

    try:
        return flask.render_template('metadata_browser/templates/metadata_browser.j2')
    except Exception as e:
        __my_logger.exception(f"Failed to render page: {e}")
        mycode.tools.error_handling.abort_flask_with_message(500, str(e))
    