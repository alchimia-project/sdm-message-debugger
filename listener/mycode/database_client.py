"""
File creator: Petri Kannisto, VDEh-Betriebsforschungsinstitut (BFI)
File created: July 2025
Editor(s): Petri Kannisto (some contributions from code by Akhilesh Chandgude)
"""

import datetime
import logging
import sqlalchemy
import types
import typing

import mycode.constants
import mycode.database_url_builder


class DatabaseClient():
    """ Client class for the database to store message information. """

    def __init__(self, env_variables: dict[str, str]) -> None:
        self.__logger = logging.getLogger( mycode.constants.DEFAULT_LOGGER_NAME)
        self.__env_variables = env_variables
        self.__engine = None
        self.__metadata = sqlalchemy.MetaData()


    # Function to enable "with" block
    def __exit__(self,
                type_: type[BaseException] | None,
                value: BaseException | None,
                traceback: types.TracebackType | None) -> bool | None:
        self.__close()


    # Function to enable "with" block
    def __enter__(self):
        self.__connect()
        return self


    def __close(self):
        
        if not self.__engine:
            self.__logger.error("Cannot close database engine - no engine present!")
            return

        try:
            self.__engine.dispose()
            self.__engine = None
            self.__logger.info("Database engine closed.")
        except Exception:
            self.__logger.exception(msg="Unexpected; failed to close database engine!")


    def __connect(self):
        
        if self.__engine:
            self.__logger.error("Database engine already exists!")
            raise Exception("Database engine already exists!")
        
        self.__logger.debug("Creating database engine...")
        
        try:

            # Connecting to database
            url_builder = mycode.database_url_builder.DatabaseUrlBuilder()
            database_url_with_credentials = url_builder.build_database_url_with_credentials(env_variables=self.__env_variables)
            self.__engine = sqlalchemy.create_engine(url=database_url_with_credentials)

            self.__metadata.bind = self.__engine
            self.__logger.info(f"Database engine created for the given URL")

        except Exception as e:
            self.__logger.exception("Failed to create database engine")
            raise e
        

    def store_message_metadata(self, message: dict[str, typing.Any], table_name: str):
        """ Stores message metadata into given table. """

        if not self.__engine:
            self.__logger.error("Cannot store message metadata - no engine present!")
            raise Exception("Cannot store message metadata - no engine present!")

        # Pick only interesting fields
        message = self.__pick_interesting_fields(message=message)

        # Adding metadata field for storage time
        message["myDateReceived"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

        # Storing the data
        self.__create_table_for_message_if_needed(message=message, table_name=table_name)
        self.__insert_data(message=message, table_name=table_name)


    def __pick_interesting_fields(self, message: dict[str, typing.Any]) -> dict[str, typing.Any]:

        fields_and_defaults = {
            "type": "",
            "id": "",
            "dateCreated": "",
            "dateModified": "",
            "dateObserved": "",
            "processName": "",
            "heatNumber": 0
        }

        result = {key: message.get(key, default_value) for key, default_value in fields_and_defaults.items()}
        return result


    def __create_table_for_message_if_needed(self, message: dict[str, typing.Any], table_name: str):
        """ Creates a table for the message if it does not exist. """

        # Code copied from Contiserver, written by Akhilesh

        try:
            table_columns = [
                sqlalchemy.Column('myRecordId', sqlalchemy.Integer, primary_key=True, autoincrement=True)
            ]

            type_mapping = {
                str: sqlalchemy.Text,
                int: sqlalchemy.Integer,
                float: sqlalchemy.Float,
                bool: sqlalchemy.Boolean
            }

            # Dynamic column creation based on field types
            for col_name, col_value in message.items():
                col_type = type_mapping.get(type(col_value), sqlalchemy.Text)  # Default to Text for unsupported types
                table_columns.append(sqlalchemy.Column(col_name, col_type))

            # Create table
            table = sqlalchemy.Table(table_name, self.__metadata, *table_columns, extend_existing=True)
            table.create(self.__engine, checkfirst=True)

        except Exception as e:
            raise Exception(f"Failed to create table {table_name}: " + str(e))
        

    def __insert_data(self, message: dict[str, typing.Any], table_name: str):

        # Code copied from Contiserver, written by Akhilesh

        try:
            try:
                message_id = message["id"]
                self.__logger.debug(f"Inserting message with ID '{message_id}'")
            except:
                self.__logger.warning(f"Failed to retrieve message ID!")
            
            table = sqlalchemy.Table(table_name, self.__metadata, autoload_with=self.__engine)
            insert_query = sqlalchemy.insert(table).values(message)

            with self.__engine.connect() as conn:
                conn.execute(insert_query)
                conn.commit()

        except Exception as e:
            raise Exception(f"Failed to insert into {table_name}: " + str(e))
        