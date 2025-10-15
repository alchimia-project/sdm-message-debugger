"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: April 2025
Editor(s): Petri Kannisto
"""

import flask
import flask_login
import logging

import mycode.tools.constants
import mycode.tools.environment
import mycode.tools.error_handling


__my_logger = logging.getLogger(mycode.tools.constants.DEFAULT_LOGGER_NAME)

root_bp = flask.Blueprint('root_bp', __name__, template_folder='../' )


@root_bp.route('', methods=['GET'])
@flask_login.login_required
def root():

    __my_logger.debug("Root page called")

    try:
        return flask.render_template(
            'root/templates/root.j2',
            build_info=mycode.tools.environment.get_build_info()
            )
    
    except Exception as e:
        __my_logger.exception(f"Failed to render page: {e}")
        mycode.tools.error_handling.abort_flask_with_message(http_status=500, message=str(e))
