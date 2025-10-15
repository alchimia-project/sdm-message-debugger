"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

import re

import mycode.tools.constants


class SqlQueryBuilder():
    """ Builds SQL queries. """

    def __init__(self, table_name: str) -> None:

        self.__FIELD_RECORD_ID = mycode.tools.constants.DBFIELD_RECORD_ID
        self.__FIELD_PROCESS = mycode.tools.constants.DBFIELD_PROCESS
        self.__FIELD_HEAT = mycode.tools.constants.DBFIELD_HEAT
        self.__FIELD_TYPE = mycode.tools.constants.DBFIELD_TYPE

        self.__validate_input_string(table_name)

        self.__table_name = table_name


    def build_get_all_column_values(self, column: str, order: str = "asc", filter_column: str = "", filter_value: str = "") -> str:
        """ Build query to get values from a column. """

        self.__validate_input_string(column)
        self.__validate_order_param(order)
        self.__validate_input_string(filter_column)
        self.__validate_input_string(filter_value)

        # Build "where" part if any
        where_part = self.__build_where_part(filter_column=filter_column, filter_value=filter_value)

        return f"select distinct {column} from {self.__table_name}{where_part} order by {column} {order};"


    def build_get_type_counts(self, process: str, heat: int) -> str:
        """ Build query to get the count of each message type. """

        self.__validate_input_string(process)
        self.__validate_input_int(heat)

        return f"select {self.__FIELD_TYPE}, count({self.__FIELD_TYPE}) as mycount" \
            f" from {self.__table_name}" \
            f" where {self.__FIELD_PROCESS} = '{process}' and {self.__FIELD_HEAT} = {heat}" \
            f" group by {self.__FIELD_TYPE}"
    

    def build_get_oldest_or_newest(self, timefield: str, process: str, heat: int, order: str, limit: int, filter_column: str = "", filter_value: str = "") -> str:
        """ Build query to get oldest or newest messages. """

        self.__validate_input_string(timefield)
        self.__validate_input_string(process)
        self.__validate_input_int(heat)
        self.__validate_order_param(order)
        self.__validate_input_int(limit)
        self.__validate_input_string(filter_column)
        self.__validate_input_string(filter_value)

        # Add filter if defined
        if filter_column:
            where_addition = f" and {filter_column} = '{filter_value}'"
        else:
            where_addition = ""

        return f"select {self.__FIELD_RECORD_ID}, {timefield}, {self.__FIELD_TYPE}\n" \
            f"from {self.__table_name}\n" \
            f"where {self.__FIELD_PROCESS} = '{process}' and {self.__FIELD_HEAT} = {heat}{where_addition}\n" \
            f"order by {timefield} {order} limit {limit};"


    def __validate_order_param(self, input_str: str):
        if not input_str in ["asc", "desc"]:
            raise Exception("Invalid order parameter")


    def __validate_input_int(self, input_int: int):
        int(input_int)  # A failure expected if the type is wrong


    def __validate_input_string(self, input_str: str):

        # To prevent SQL injection, allowing certain chars only. Assuming this is enough.

        compiled_pattern = re.compile(r'[a-zA-Z0-9-_]{0,30}$')

        if not compiled_pattern.match(input_str):
            raise Exception("Illegal input string (characters or length)")
        
    
    def __build_where_part(self, filter_column: str, filter_value: str):

        if not filter_column:
            return ""  # No filter defined

        if filter_value == mycode.tools.constants.EMPTY_VALUE_IN_API:
            return f' where {filter_column} = "" or {filter_column} is null'
        else:
            return f' where {filter_column} = "{filter_value}"'
