"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: April 2025
Editor(s): Petri Kannisto
"""

import dotenv
import logging
import os

import mycode.tools.constants


def get_environment_variables() -> dict[str, str]:
    """
    Gathers the known environment variables into a dictionary.
    """
    
    dotenv.load_dotenv()
    var_names_and_defaults = {
        
        # The defaults for database can be empty now that SQLite does not need such:
        mycode.tools.constants.ENV_LOGIN_MODE: "none",
        mycode.tools.constants.ENV_LOGIN_PAGE_EXTERNAL_URL: "",
        mycode.tools.constants.ENV_SESSION_DOMAIN_NAME: "",
        mycode.tools.constants.ENV_SECRET_KEY: "",
        mycode.tools.constants.ENV_URL_PATH_PREFIX: "",
        mycode.tools.constants.ENV_DB_HOST: "",
        mycode.tools.constants.ENV_DB_PORT: "",
        mycode.tools.constants.ENV_DB_NAME: "",
        mycode.tools.constants.ENV_DB_TABLES: "",
        mycode.tools.constants.ENV_DB_USERNAME: "",
        mycode.tools.constants.ENV_DB_PASSWORD: ""
        }
    
    final_values = {}

    # Read environment variables.
    # Not printing anything here as assuming the DB URL will be printed anyway when requested.
    for key, value in var_names_and_defaults.items():
        final_value = str(os.getenv(key, value))
        final_values[key] = final_value

    my_logger = logging.getLogger(mycode.tools.constants.DEFAULT_LOGGER_NAME)

    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_LOGIN_MODE, final_values)
    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_LOGIN_PAGE_EXTERNAL_URL, final_values)
    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_SESSION_DOMAIN_NAME, final_values)
    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_URL_PATH_PREFIX, final_values)
    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_DB_HOST, final_values)
    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_DB_PORT, final_values)
    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_DB_NAME, final_values)
    __log_one_environment_var(my_logger, mycode.tools.constants.ENV_DB_TABLES, final_values)

    return final_values


def get_build_info() -> str:
    """
    Gets build information if available.
    """

    # Expecting the Dockerfile to generate the build info file.
    # If it does not exist, no information can be returned.

    work_dir = os.getcwd()
    build_info_filepath = os.path.join(work_dir, "build_info.txt")

    # Build info file exists?
    if os.path.isfile(build_info_filepath):

        with open(build_info_filepath) as file_content:
            build_info_file_content = file_content.read().strip()

    else:        
        build_info_file_content = ""

    if build_info_file_content:
        return build_info_file_content
    else:
        return "-"  # No build info available


def __log_one_environment_var(my_logger: logging.Logger, my_key: str, my_dict: dict[str, str]):

    my_logger.info(f"ENV: {my_key}={my_dict[my_key]}")
