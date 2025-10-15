"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

import os

import mycode.tools.constants


class DatabaseUrlBuilder():
    """ Build the database URL. """

    def __init__(self) -> None:
        pass  # Empty function body as of now


    def build_database_url(self, env_variables: dict[str, str]) -> str:
        """ Build database URL from environment variables. """

        # Get config values
        host = self.__try_from_dict(env_variables, mycode.tools.constants.ENV_DB_HOST)
        port = self.__try_from_dict(env_variables, mycode.tools.constants.ENV_DB_PORT)
        database_name = self.__try_from_dict(env_variables, mycode.tools.constants.ENV_DB_NAME)
        username = self.__try_from_dict(env_variables, mycode.tools.constants.ENV_DB_USERNAME)
        password = self.__try_from_dict(env_variables, mycode.tools.constants.ENV_DB_PASSWORD)

        is_everything_configured = host and port and database_name and username and password
        is_something_configured = host or port or database_name or username or password

        if not is_something_configured:
            # No config -> default to SQLite
            db_file_path = os.path.join(os.getcwd(), "db_dev", "dev.db")
            database_url = f"sqlite:///{db_file_path}"
            return database_url

        if not is_everything_configured:
            raise Exception("Inconsistent database configuration")

        return f'mysql+mysqldb://{username}:{password}@{host}:{port}/{database_name}'
    

    def __try_from_dict(self, my_dict: dict[str, str], key: str):
        if key in my_dict:
            return my_dict[key]
        else:
            return ""
        