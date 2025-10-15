"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

class TableNameManager():
    """ Manages the configured table names. A separate class 
    was created for a clear error handling."""

    def __init__(self) -> None:
        self.__names = []


    def populate(self, table_names: str):
        """ Populates the object from the configured names. """
        
        self.__names = []

        if not table_names.strip():
            return  # Empty input
        
        self.__names = table_names.split(";")


    def get_at(self, index_str: str) -> str:
        """ Get the table name at given index. """
        try:
            return self.__names[int(index_str)]
        except Exception:
            raise Exception(f"Unknown table name index '{index_str}'")
    

    def get_list(self) -> list[str]:
        """ Get all table names. """
        return self.__names
