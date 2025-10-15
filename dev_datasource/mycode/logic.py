"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: November 2024
Editor(s): Petri Kannisto
"""

import json
import kafka
import time


class Logic():
    """ Application logic. """

    def __init__(self, print_fcn, config: object, messages: list[object]):

        self.__print_to_log = print_fcn
        self.__config = config
        self.__messages = messages
        self.__endpoint = self.__config["kafka_endpoint"]

        self.__print_to_log(f"Creating client with endpoint {self.__endpoint}...")
        self.__kafka_producer = kafka.KafkaProducer(
            bootstrap_servers=self.__endpoint,
            max_block_ms=self.__config["timeout_ms"], # (Send?) timeout in ms
            request_timeout_ms=self.__config["timeout_ms"] # Another timeout, unsure what actually
            )
        self.__print_to_log("Client object created.")


    def run(self):
        """ Run the workflow. """

        # Publishing the messages defined in the message file

        topic_for_publish = self.__config["topic_for_publish"]
        self.__print_to_log(f"Publishing to {self.__endpoint}; topic {topic_for_publish}")

        self.__print_to_log("Publishing {0} messages".format(len(self.__messages)))

        # Publish the messages
        for one_message in self.__messages:
            
            # Encode and publish the message
            message_str = json.dumps(one_message)
            message_bytes = message_str.encode("utf-8")
            self.__kafka_producer.send(
                topic_for_publish,
                message_bytes
                ).get(timeout=7)

            message_type = one_message["type"]
            self.__print_to_log("Published " + message_type)

            time.sleep(2) # Wait n seconds


    def close(self):
        """ Close the object. """

        if self.__kafka_producer:
            self.__print_to_log("Closing the producer...")
            self.__kafka_producer.close()
            self.__print_to_log("Closed.") # No idea why it takes to long to close the object...
