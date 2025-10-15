"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: November 2024
Editor(s): Petri Kannisto
"""

import datetime
import json
import os
import pytz

import mycode.logic


def main():

    try:

        config = __get_object_from_json_file("config.json")
        messages=__get_messages_from_file()

        application_logic = mycode.logic.Logic(
            print_fcn=__print_to_log,
            config=config,
            messages=messages
            )
        application_logic.run()

    except Exception as e:

        __print_to_log(str(e))
    
    if application_logic:
            application_logic.close()

    __print_to_log("Quitting.")
    


def __get_messages_from_file() -> list[object]:

    return __get_object_from_json_file("example_data.json")


def __get_object_from_json_file(filename: str) -> object|list[object]:

    filepath = os.path.join(os.getcwd(), filename)

    with open(filepath) as file_stream:
        objects_from_file = json.load(file_stream)
    
    return objects_from_file

def __print_to_log(text_to_print: str):

        timestamp = datetime.datetime.now(pytz.timezone("Europe/Berlin"))
        print("[kafka-datasource] {0}: {1}".format(timestamp, text_to_print))


if __name__ == "__main__":
    main()
