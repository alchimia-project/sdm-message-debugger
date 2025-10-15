"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: July 2025
Editor(s): Petri Kannisto
"""

import datetime
import flask
import flask_login
import json
import logging

import mycode.backend
import mycode.backend.api
import mycode.backend.authentication.user
import mycode.tools.constants
import mycode.tools.environment
import mycode.tools.error_handling
import mycode.tools.path_prefix_middleware


def create_app() -> flask.Flask:
    """ Create the objects required for the web application """

    print("Starting...")

    try:
        env_config = mycode.tools.environment.get_environment_variables()
        
        # Print build info and set up logging
        build_info_string = f"Build information: {mycode.tools.environment.get_build_info()}"
        print(build_info_string)

        my_logger = __set_up_logger()

    except Exception as e:
        print(f"Failed to initialize the app! Quitting. {str(e)}")
        raise e

    try:
        print(f"Logging level: {my_logger.getEffectiveLevel()}")
        my_logger.info(build_info_string)

    except Exception as e:
        print(f"Failed to initialize the app! Quitting. {str(e)}")
        raise e

    try:
        app = __init_app(env_config=env_config, my_logger=my_logger)
        __setup_auth_domain(my_logger=my_logger, app=app, env_config=env_config)
        __setup_login(my_logger=my_logger, app=app)
        return app
    
    except Exception as e:
        my_logger.exception(f"App startup failed: {e}")
        raise e


def __set_up_logger() -> logging.Logger:

    # Gunicorn uses logging package too.
    # This could cause conflicts, and if we use debug as the level
    # for our own printouts, we do not want this for Gunicorn.
    # Thus, we create our own logging object.

    print("Setting up logger...")

    # Disable Gunicorn access logs (I hate Gunicorn's way
    # to hijack logging and want to use my own instead)
    logging.getLogger("gunicorn.access").addHandler(logging.NullHandler())

    # Configuring logging to print to stdout only
    my_logger = logging.getLogger(mycode.tools.constants.DEFAULT_LOGGER_NAME)
    my_handler = logging.StreamHandler()

    # These lines prevent Gunicorn from overriding our settings:
    my_handler.setLevel(logging.DEBUG)
    my_logger.setLevel(logging.DEBUG)
    
    # To prevent Gunicorn logger from duplicating the messages
    my_logger.propagate = False
    
    my_formatter = logging.Formatter(f'%(asctime)s; %(levelno)s; %(levelname)-8s; %(module)s; %(funcName)s(...); "%(message)s"')
    my_handler.setFormatter(my_formatter)
    my_logger.addHandler(my_handler)
    
    return my_logger


def __init_app(env_config: dict[str, str], my_logger: logging.Logger):

    my_logger.info("Initializing...")
    url_path_prefix = env_config[mycode.tools.constants.ENV_URL_PATH_PREFIX]
    my_logger.info(f"URL path prefix is '{url_path_prefix}'")

    app = flask.Flask(__name__)

    # Setting up URL path prefix for the app
    app.wsgi_app = mycode.tools.path_prefix_middleware.PathPrefixMiddleware(
        app=app.wsgi_app, prefix=url_path_prefix
    )

    # Add backend API
    mycode.backend.api.add_to_app(app=app)

    # Register supporting blueprints
    from mycode.frontend.authentication.authentication import authentication_bp
    from mycode.frontend.root.root import root_bp
    from mycode.frontend.static_file_server.static_file_server import static_file_server_bp
    app.register_blueprint(authentication_bp, url_prefix="/")
    app.register_blueprint(root_bp, url_prefix="/")
    app.register_blueprint(static_file_server_bp, url_prefix="/")

    # Register blueprints for the pages
    from mycode.frontend.metadata_browser.metadata_browser import metadata_browser_bp
    app.register_blueprint(metadata_browser_bp, url_prefix="/")


    @app.context_processor
    def inject_url_path_prefix():
        # Inject URL prefix so that the templates can access it
        return dict(webapp_url_path_prefix=url_path_prefix)
    

    # Handler for REST API errors
    @app.errorhandler(mycode.tools.error_handling.MyHttpException)
    def handle_my_http_exception(e: mycode.tools.error_handling.MyHttpException):
        return flask.Response(
            status=e.get_http_status(),
            mimetype="application/json",
            response=json.dumps(e.get_error_description_object())
        )
    
    # "Not found" error handler
    @app.errorhandler(404)
    def handle_404_not_found(e):
        http_status = 404
        error_description_json = mycode.tools.error_handling.create_error_info_dict(
            message=str(e),
            http_status=http_status,
            request_url=flask.request.url
        )
        return flask.Response(
            status=http_status,
            mimetype="application/json",
            response=json.dumps(error_description_json)
        )

    # Generic error handler
    @app.errorhandler(Exception)
    def handle_exception(e: Exception):
        http_status = 500  # Default to "internal server error"
        error_description_json = mycode.tools.error_handling.create_error_info_dict(
            message=str(e),
            http_status=http_status,
            request_url=flask.request.url
        )
        return flask.Response(
            status=http_status,
            mimetype="application/json",
            response=json.dumps(error_description_json)
        )

    my_logger.info("Initialization done.")
    return app


def __setup_auth_domain(my_logger: logging.Logger, app: flask.Flask, env_config: dict[str, str]):
    """ Setting up domain for the scope of authentication as well as other related settings. """

    # Setting up the secret key. This should be configured separately for each deployment.
    # To enable SESSION_DOMAIN_NAME to work as expected, the secret key should
    # be the same for each participating webapp instance.
    config_secret_key = env_config[mycode.tools.constants.ENV_SECRET_KEY]
    if not config_secret_key:
        config_secret_key = "8jsdf23zH8OItPO"
        my_logger.warning("Secret key not configured! Falling back to default.")
    app.secret_key = (config_secret_key)

    base_domain_for_shared_sessions = env_config[mycode.tools.constants.ENV_SESSION_DOMAIN_NAME]
    config_item_session_domain_name = "SESSION_COOKIE_DOMAIN"

    # To enable sharing the login across subdomains, set the session domain if configured.
    # To test this locally:
    # 1. Edit `hosts` file to resolve two subdomains to 127.0.0.1 (like "dev1.mydomain.local" and "dev2.mydomain.local")
    # 2. Configure "SESSION_DOMAIN_NAME" to "mydomain.local" with .env file
    # 3. Start the app and access with subdomain 1; log in
    # 4. Access the app from subdomain 2; expect the same login session to apply to both
    if base_domain_for_shared_sessions:
        my_logger.info(f"{config_item_session_domain_name} is '{base_domain_for_shared_sessions}' to share the login session")
        app.config[config_item_session_domain_name] = base_domain_for_shared_sessions
    else:
        my_logger.info(f"{mycode.tools.constants.ENV_SESSION_DOMAIN_NAME} not configured to define {config_item_session_domain_name} -> shared login sessions disabled")


def __setup_login(my_logger: logging.Logger, app: flask.Flask):

    my_logger.info("Login setup starting")

    # Initialize the LoginManager
    login_manager = flask_login.LoginManager(app)
    login_manager.init_app(app)
    login_manager.login_view = "authentication_bp.login"

    # Define a user loader function for Flask-Login
    @login_manager.user_loader
    def load_user(id):
        return mycode.backend.authentication.user.User(id=id)

    # Defining session expiration time
    app.permanent_session_lifetime = datetime.timedelta(hours=9)

    my_logger.info("Login setup done")
