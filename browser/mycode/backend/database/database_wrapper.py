"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

import logging
import pandas
import sqlalchemy
import types

import mycode.backend.database.sql_query_builder
import mycode.tools.constants
import mycode.tools.error_handling


class DatabaseWrapper():
    """ Wraps the logic of database integration. """

    def __init__(self,
                 database_url: str,
                 query_builder: mycode.backend.database.sql_query_builder.SqlQueryBuilder
                 ) -> None:
        
        self.__FIELD_RECORD_ID = mycode.tools.constants.DBFIELD_RECORD_ID
        self.__FIELD_PROCESS = mycode.tools.constants.DBFIELD_PROCESS
        self.__FIELD_HEAT = mycode.tools.constants.DBFIELD_HEAT
        self.__FIELD_TYPE = mycode.tools.constants.DBFIELD_TYPE

        self.__query_builder = query_builder

        self.__logger = logging.getLogger(mycode.tools.constants.DEFAULT_LOGGER_NAME)
        self.__engine = None
        self.__metadata = sqlalchemy.MetaData()
        self.__database_url = database_url


    def __enter__(self):
        
        if self.__engine:
            self.__logger.error("Database engine already exists!")
            raise Exception("Database engine already exists!")
        
        self.__logger.debug("Creating database engine...")
        
        try:
            self.__engine = sqlalchemy.create_engine(url=self.__database_url)
            self.__metadata.bind = self.__engine
            self.__logger.info(f"Database engine created: {self.__database_url}")

        except Exception as e:
            self.__logger.exception("Failed to create database engine")
            raise e
        
        return self
    

    def __exit__(self,
                type_: type[BaseException] | None,
                value: BaseException | None,
                traceback: types.TracebackType | None) -> bool | None:
        
        if not self.__engine:
            self.__logger.error("Cannot close database engine - no engine present!")
            return

        try:
            self.__engine.dispose()
            self.__engine = None
            self.__logger.info("Database engine closed.")
        except Exception:
            self.__logger.exception(msg="Unexpected; failed to close database engine!")


    def get_process_names(self) -> list[str]:
        """ Get all process names. """

        query = self.__query_builder.build_get_all_column_values(column=self.__FIELD_PROCESS)
        result_dataframe = pandas.read_sql(sql=query, con=self.__require_engine())

        # Get data
        process_names = result_dataframe.astype(str).values.flatten().tolist()

        # Replace any empty items with the respective symbol suitable for REST APIs
        empty_found = False
        if "" in process_names:
            process_names.remove("")
            empty_found = True
        if None in process_names:
            process_names.remove(None)
            empty_found = True
        if empty_found:
            process_names.insert(0, mycode.tools.constants.EMPTY_VALUE_IN_API)

        return process_names
    

    def get_heat_numbers(self, process: str) -> list[int]:
        """ Get all heat numbers for given process. """

        query = self.__query_builder.build_get_all_column_values(
            column=self.__FIELD_HEAT, order="desc", filter_column=self.__FIELD_PROCESS, filter_value=process
            )
        result_dataframe = pandas.read_sql(sql=query, con=self.__require_engine())

        return result_dataframe.astype(int).values.flatten().tolist()

    
    def get_message_data(self, process: str, heat: int, time_field: str) -> dict[str, object]:
        """ Retrieve message data for given heat. """

        self.__require_engine()

        if time_field not in [
                mycode.tools.constants.DBFIELD_RECEIVED,
                mycode.tools.constants.DBFIELD_DATECREATED,
                mycode.tools.constants.DBFIELD_DATEMODIFIED
                ]:
                raise mycode.tools.error_handling.MyHttpException(message="Invalid timefield parameter", http_status=500)

        # Getting count of each message type
        query_type_counts = self.__query_builder.build_get_type_counts(process=process, heat=heat)
        result_type_counts = pandas.read_sql(sql=query_type_counts, con=self.__require_engine())
        
        # Getting newest and oldest messages for the heat
        query_newest_message = self.__query_builder.build_get_oldest_or_newest(
            timefield=time_field, process=process, heat=heat, order="desc", limit=1
            )
        query_oldest_message = self.__query_builder.build_get_oldest_or_newest(
            timefield=time_field, process=process, heat=heat, order="asc", limit=1
            )
        result_newest_message = pandas.read_sql(sql=query_newest_message, con=self.__require_engine())
        result_oldest_message = pandas.read_sql(sql=query_oldest_message, con=self.__require_engine())

        # Return value skeleton:
        return_value = {
            "oldest_message": {
                "type": result_oldest_message[self.__FIELD_TYPE].iloc[0],
                "time": result_oldest_message[time_field].iloc[0]
            },
            "newest_message": {
                "type": result_newest_message[self.__FIELD_TYPE].iloc[0],
                "time": result_newest_message[time_field].iloc[0]
            },
            "message_types": [

            ]
        }

        self.__logger.debug(f"Message types found: {len(result_type_counts.index)}")

        for index, row in result_type_counts.iterrows():
            table_row_count = row[f"mycount"]
            return_value["message_types"].append(
                {
                    "type": row["type"],
                    "count": table_row_count,
                    "times": self.__get_oldest_and_newest_timestamps_for_type(
                        process=process, heat=heat, message_type=row["type"], time_field=time_field, table_row_count=table_row_count
                        )
                }
            )

        return return_value


    def __get_oldest_and_newest_timestamps_for_type(
            self, process: str, heat: int, message_type: str, time_field: str, table_row_count: int
            ) -> list[str]:
        """ Get list of oldest and newest messages, including both ends """

        max_items_to_get = 10
        oldest = self.__get_oldest_or_newest_messages_for_type(
            process=process, heat=heat, order="asc", message_type=message_type, time_field=time_field, max_items=max_items_to_get
        )
        newest = self.__get_oldest_or_newest_messages_for_type(
            process=process, heat=heat, order="desc", message_type=message_type, time_field=time_field, max_items=max_items_to_get
        )

        # We want the newest to the bottom
        newest = list(reversed(newest))

        # Joining oldest and newest timestamps, separated by "..." if no overlap.
        # Avoiding duplicates by looking at the record ID.
        return_value = []
        already_added_ids = []

        for my_tuple in oldest:
            return_value.append(my_tuple[2])
            already_added_ids.append(my_tuple[0])
        
        if table_row_count > 2 * max_items_to_get:
            # Some items have been truncated
            return_value.append("...")

        for my_tuple in newest:
            # Do not add if overlap
            if my_tuple[0] not in already_added_ids:
                return_value.append(my_tuple[2])
                already_added_ids.append(my_tuple[0])

        self.__logger.debug(f"For {heat}/{message_type}, returning messages: {','.join(str(x) for x in already_added_ids)}")

        return return_value


    def __get_oldest_or_newest_messages_for_type(
            self, process: str, heat: int, order: str, message_type: str, time_field: str, max_items: int
            ) -> list[tuple[int, str, str]]:
        """ Get oldest or newest messages for given message type """
        
        # Limit: this is how many values are included from both ends at maximum
        sql_query = self.__query_builder.build_get_oldest_or_newest(
            timefield=time_field, process=process, heat=heat, order=order,
            limit=max_items, filter_column=self.__FIELD_TYPE, filter_value=message_type
        )
        result_dataframe = pandas.read_sql(sql=sql_query, con=self.__require_engine())
        return_value = []

        for index, row in result_dataframe.iterrows():
            return_value.append((row[self.__FIELD_RECORD_ID], row[self.__FIELD_TYPE], row[time_field]))

        return return_value


    def __require_engine(self) -> sqlalchemy.Engine:
        
        if not self.__engine:
            self.__logger.error("Cannot get message metadata - no engine present!")
            raise Exception("Cannot get message metadata - no engine present!")
        
        return self.__engine
