"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: May 2025
Editor(s): Petri Kannisto
"""


import flask
import flask_login
import logging

import mycode.backend
import mycode.backend.authentication
import mycode.backend.authentication.user
import mycode.tools.constants
import mycode.tools.environment
import mycode.tools.error_handling


__my_logger = logging.getLogger(mycode.tools.constants.DEFAULT_LOGGER_NAME)

# Setting up the blueprint
authentication_bp = flask.Blueprint('authentication_bp',
    __name__,
    template_folder='../'
)

__env_config = mycode.tools.environment.get_environment_variables()


@authentication_bp.route('/login', methods=['GET', 'POST'])
def login():

    try:
        login_mode = __env_config[mycode.tools.constants.ENV_LOGIN_MODE]
        login_page_external_url = __env_config[mycode.tools.constants.ENV_LOGIN_PAGE_EXTERNAL_URL]

        requested_http_method = flask.request.method

        if requested_http_method == 'GET':

            # Render login page
            return flask.make_response(
                flask.render_template(
                    'authentication/templates/login.j2',
                    login_mode=login_mode,
                    login_page_external_url=login_page_external_url
                    )
                )

        elif requested_http_method == 'POST':

            # This branch should be executed only when login is disabled!
            redirect_url = __handle_login_post(login_mode=login_mode, login_page_external_url=login_page_external_url)
            return flask.redirect(redirect_url)

    except mycode.tools.error_handling.MyHttpException as e:
        __my_logger.exception(f"Login page failed: {e}")
        raise e
    except Exception as e:
        __my_logger.exception(f"Login page failed: {e}")
        raise mycode.tools.error_handling.MyHttpException(message=f"Login page failed: {e}")

    error_message = f"Unexpected HTTP method {requested_http_method}"
    __my_logger.error(error_message)
    raise mycode.tools.error_handling.MyHttpException(message=error_message, http_status=400)


def __handle_login_post(login_mode: str, login_page_external_url: str) -> str:

    # "Logging in" now that all pages require a login session.
    if login_mode != mycode.tools.constants.ENV_LOGIN_MODE_VALUE_NONE:
        raise mycode.tools.error_handling.MyHttpException(
            message="Unexpected POST when login not disabled", http_status=400
            )
    if login_page_external_url:
        raise mycode.tools.error_handling.MyHttpException(
            message="Login misconfiguration encountered", http_status=500
            )
    
    # Create login session with no actual authentication
    user_object = mycode.backend.authentication.user.User(id="default_user")
    flask_login.login_user(user_object)

    # Redirect to front page
    return flask.url_for('root_bp.root')
