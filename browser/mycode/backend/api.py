"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

# This module defines the backend API and maps this to the actual logic, implemented in other files.


import flask
import flask_login
import logging

import mycode.backend.database.database_url_builder
import mycode.backend.database.database_wrapper
import mycode.backend.database.sql_query_builder
import mycode.backend.database.table_name_manager
import mycode.tools.constants
import mycode.tools.environment
import mycode.tools.error_handling


__PARENT_PATH = "/backend"
__LOGGER = logging.getLogger(mycode.tools.constants.DEFAULT_LOGGER_NAME)
__env_config = mycode.tools.environment.get_environment_variables()
__database_table_name_manager = mycode.backend.database.table_name_manager.TableNameManager()


def add_to_app(app: flask.Flask):
    """ Add backend API to the app object. """

    # This resource enables a verification whether the backend is running and reachable
    @app.route(__PARENT_PATH)
    @flask_login.login_required
    def get_root():
        return "The backend is running :)"

    try:
        # Parsing database tables
        __database_table_name_manager.populate(__env_config[
            mycode.tools.constants.ENV_DB_TABLES
            ])
    except Exception as e:
        __LOGGER.exception("Failed to parse database tables")
        raise Exception(f"Failed to parse database tables: {e}")

    # Add database wrapper resources
    __add_database_wrapper(app=app)


def __add_database_wrapper(app: flask.Flask):

    @app.route(__PARENT_PATH + "/tables")
    @flask_login.login_required
    def get_tables() -> flask.Response:
        """ Get all table references available. """

        try:
            tables_list = __database_table_name_manager.get_list()
            return_value = []

            # The table names are not referred to directly but by index
            for index, table_name in enumerate(tables_list):
                return_value.append([index, table_name])
            
            return flask.jsonify(return_value)
        
        except Exception as e:
            __LOGGER.exception("process_names resource failed")
            raise mycode.tools.error_handling.MyHttpException(message=str(e), http_status=500)


    @app.route(__PARENT_PATH + "/process_names/<table>")
    @flask_login.login_required
    def get_process_names(table: str) -> flask.Response:
        """ Get all process names. """

        try:
            database_url = __get_database_url_from_config()
            query_builder = __get_query_builder(
                table_name=__database_table_name_manager.get_at(table)
                )
            
            with mycode.backend.database.database_wrapper.DatabaseWrapper(
                database_url=database_url, query_builder=query_builder
            ) as database_logic:
                return flask.jsonify(
                    database_logic.get_process_names()
                    )
        except Exception as e:
            __LOGGER.exception("process_names resource failed")
            raise mycode.tools.error_handling.MyHttpException(message=str(e), http_status=500)


    @app.route(__PARENT_PATH + "/heat_numbers/<table>/<process>")
    @flask_login.login_required
    def get_heat_numbers(table: str, process: str) -> flask.Response:
        """ Get all heat numbers in given process. """

        try:
            database_url = __get_database_url_from_config()
            query_builder = __get_query_builder(
                table_name=__database_table_name_manager.get_at(table)
                )
            
            with mycode.backend.database.database_wrapper.DatabaseWrapper(
                database_url=database_url, query_builder=query_builder
            ) as database_logic:
                return flask.jsonify(
                    database_logic.get_heat_numbers(process=process)
                    )
        except Exception as e:
            __LOGGER.exception("heat_numbers resource failed")
            raise mycode.tools.error_handling.MyHttpException(message=str(e), http_status=500)


    @app.route(__PARENT_PATH + "/messages/<table>/<process>/<heat>")
    @flask_login.login_required
    def get_messages(table: str, process: str, heat: str) -> flask.Response:
        """ Get message data. """

        # This indicates which field shall be used for querying
        time_field = flask.request.args.get("timefield")

        if not time_field:
            time_field = mycode.tools.constants.DBFIELD_RECEIVED
            __LOGGER.debug(f"No 'timefield' parameter given, defaulting to '{time_field}'")

        try:
            heat_int = int(heat)
        except:
            raise mycode.tools.error_handling.MyHttpException("Expected int for heat number", http_status=400)

        try:
            database_url = __get_database_url_from_config()
            query_builder = __get_query_builder(
                table_name=__database_table_name_manager.get_at(table)
            )
            
            with mycode.backend.database.database_wrapper.DatabaseWrapper(
                database_url=database_url, query_builder=query_builder
            ) as database_logic:
                return flask.jsonify(
                    database_logic.get_message_data(process=process, heat=heat_int, time_field=time_field)
                    )
        except Exception as e:
            __LOGGER.exception("messages resource failed")
            raise mycode.tools.error_handling.MyHttpException(message=str(e), http_status=500)


def __get_query_builder(table_name: str) -> mycode.backend.database.sql_query_builder.SqlQueryBuilder:
    return mycode.backend.database.sql_query_builder.SqlQueryBuilder(table_name=table_name)


def __get_database_url_from_config() -> str:
    
    url_builder = mycode.backend.database.database_url_builder.DatabaseUrlBuilder()
    return url_builder.build_database_url(env_variables=__env_config)
