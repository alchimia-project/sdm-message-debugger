"""
File creator: Petri Kannisto, VDEh-Betriebsforschungsinstitut (BFI)
File created: July 2025
Editor(s): Petri Kannisto
"""

import datetime
import json
import os
import typing
import uuid


class MessageSource:
    """ Provides message data. """

    def __init__(self):
        pass


    def get_messages_for_dev_from_file(self, filename: str) -> list[dict[str, typing.Any]]:
        """ Return test data from a file. """
        
        filepath = os.path.join(os.getcwd(), "test_data", filename)

        with open(filepath) as f:
            return json.load(f)


    def get_messages_for_dev(self) -> list[dict[str, typing.Any]]:
        """ Generate some messages for development """

        round_id = str(uuid.uuid4())
        timestamp_1_1_0 = datetime.datetime.now(datetime.timezone.utc)
        timestamp_1_1_1 = timestamp_1_1_0 + datetime.timedelta(seconds=5)
        timestamp_1_1_2 = timestamp_1_1_0 + datetime.timedelta(seconds=10)
        timestamp_1_2_0 = timestamp_1_1_0 + datetime.timedelta(minutes=1)
        timestamp_2_1_0 = timestamp_1_1_0 + datetime.timedelta(minutes=2)
        
        return [
            {
                "type": "EAFCyclicData",
                "id": round_id + "_0",
                "dateCreated": timestamp_1_1_0.isoformat(),
                "dateModified": timestamp_1_1_0.isoformat(),
                "dateObserved": timestamp_1_1_0.isoformat(),
                "processName": "dev_eaf1",
                "heatNumber": 10001
            },
            {
                "type": "EAFCyclicData",
                "id": round_id + "_1",
                "dateCreated": timestamp_1_1_1.isoformat(),
                "dateModified": timestamp_1_1_1.isoformat(),
                "dateObserved": timestamp_1_1_1.isoformat(),
                "processName": "dev_eaf1",
                "heatNumber": 10001
            },
            {
                "type": "MaterialAddition",
                "id": round_id + "_2",
                "dateCreated": timestamp_1_1_2.isoformat(),
                "dateModified": timestamp_1_1_2.isoformat(),
                "dateObserved": timestamp_1_1_2.isoformat(),
                "processName": "dev_eaf1",
                "heatNumber": 10001
            },
            {
                "type": "EAFCyclicData",
                "id": round_id + "_3",
                "dateCreated": timestamp_1_2_0.isoformat(),
                "dateModified": timestamp_1_2_0.isoformat(),
                "dateObserved": timestamp_1_2_0.isoformat(),
                "processName": "dev_eaf1",
                "heatNumber": 10002
            },
            {
                "type": "EAFCyclicData",
                "id": round_id + "_4",
                "dateCreated": timestamp_2_1_0.isoformat(),
                "dateModified": timestamp_2_1_0.isoformat(),
                "dateObserved": timestamp_2_1_0.isoformat(),
                "processName": "dev_eaf2",
                "heatNumber": 20001
            },
            {  # Supported fields missing -> defaults expected to appear into DB table
                "foo": "bar"
            }  
        ]  
