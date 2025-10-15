"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: April 2025
Editor(s): Petri Kannisto
"""

import dotenv
import logging
import os

import mycode.constants


def get_environment_variables() -> dict[str, str]:
    """
    Gathers the known environment variables into a dictionary.
    """
    
    dotenv.load_dotenv()
    var_names_and_defaults = {
        
        # The defaults for database can be empty now that SQLite does not need such:
        mycode.constants.ENV_DB_HOST: "",
        mycode.constants.ENV_DB_PORT: "",
        mycode.constants.ENV_DB_NAME: "",
        mycode.constants.ENV_DB_TABLE: "",
        mycode.constants.ENV_DB_USERNAME: "",
        mycode.constants.ENV_DB_PASSWORD: "",

        # No values needed for file-based data input either:
        mycode.constants.ENV_INPUTDATABROKER_HOST: "",
        mycode.constants.ENV_INPUTDATABROKER_PORT: "",
        mycode.constants.ENV_INPUTDATABROKER_TOPIC: "",
        mycode.constants.ENV_INPUTDATABROKER_GROUP_ID: ""
        }
    
    final_values = {}

    # Read environment variables.
    # Not printing anything here as assuming the DB URL will be printed anyway when requested.
    for key, value in var_names_and_defaults.items():
        final_value = str(os.getenv(key, value))
        final_values[key] = final_value

    my_logger = logging.getLogger(mycode.constants.DEFAULT_LOGGER_NAME)

    __log_one_environment_var(my_logger, mycode.constants.ENV_DB_HOST, final_values)
    __log_one_environment_var(my_logger, mycode.constants.ENV_DB_PORT, final_values)
    __log_one_environment_var(my_logger, mycode.constants.ENV_DB_NAME, final_values)
    __log_one_environment_var(my_logger, mycode.constants.ENV_DB_TABLE, final_values)
    __log_one_environment_var(my_logger, mycode.constants.ENV_INPUTDATABROKER_HOST, final_values)
    __log_one_environment_var(my_logger, mycode.constants.ENV_INPUTDATABROKER_PORT, final_values)
    __log_one_environment_var(my_logger, mycode.constants.ENV_INPUTDATABROKER_TOPIC, final_values)
    __log_one_environment_var(my_logger, mycode.constants.ENV_INPUTDATABROKER_GROUP_ID, final_values)

    return final_values


def __log_one_environment_var(my_logger: logging.Logger, my_key: str, my_dict: dict[str, str]):

    my_logger.info(f"ENV: {my_key}={my_dict[my_key]}")
