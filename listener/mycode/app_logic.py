"""
File creator: Petri Kannisto, VDEh-Betriebsforschungsinstitut (BFI)
File created: July 2025
Editor(s): Petri Kannisto
"""

import json
import logging
import os
import time

import mycode.constants
import mycode.database_client
import mycode.environment
import kafka
import mycode.message_source


class AppLogic():
    """ Orchestrates the application logic. """

    def __init__(self) -> None:
        self.__my_logger = logging.getLogger(mycode.constants.DEFAULT_LOGGER_NAME)
        self.__env_variables = mycode.environment.get_environment_variables()


    def run(self):
        """ This function orchestrates the application logic. """

        self.__setup_log_handlers()

        try:

            # Log build information
            self.__my_logger.info(f"Build information: '{self.__get_build_info()}'")
            self.__my_logger.debug("Connecting to database")
            
            # Connect to database
            with mycode.database_client.DatabaseClient(env_variables=self.__env_variables) as database_client:

                if self.__is_kafka_configured():

                    self.__my_logger.info("Kafka consumer is being set up")
                    kafka_consumer = self.__setup_kafka_consumer()

                    for consumer_record in kafka_consumer:
                        self.__consume_message_from_kafka(
                            database_client=database_client,
                            consumer_record=consumer_record
                            )

                else:
                    self.__consume_messages_from_file(database_client=database_client)
                    
        except Exception as e:
            self.__my_logger.exception(e)
            self.__my_logger.critical("Cannot recover. Quitting.")


    def __consume_message_from_kafka(self, database_client: mycode.database_client.DatabaseClient, consumer_record):

        self.__my_logger.debug("Just got one message from Kafka!")

        try:
            record_value = consumer_record.value

            if not isinstance(record_value, dict):
                # Funnily, this is dict when testing locally in Docker but string in production Kubernetes
                record_value = json.loads(consumer_record.value)
            
            database_client.store_message_metadata(
                message=record_value, table_name=self.__env_variables[mycode.constants.ENV_DB_TABLE]
                )
        except Exception:
            self.__my_logger.exception("Failed to consume Kafka message")


    def __consume_messages_from_file(self, database_client: mycode.database_client.DatabaseClient):

        self.__my_logger.info("Taking debug messages from a file!")
        #message_provider = message_source.get_messages_for_dev()
        message_source = mycode.message_source.MessageSource()
        message_provider = message_source.get_messages_for_dev_from_file("contiserver_test_file.json")

        self.__my_logger.debug("Run until messages are no more")

        for message in message_provider:
            time.sleep(0.111)  # Generate some delay to have millisecond-level differences in storage time
            self.__my_logger.debug("Processing one message!")
            database_client.store_message_metadata(
                message=message, table_name=self.__env_variables[mycode.constants.ENV_DB_TABLE]
                )


    def __setup_log_handlers(self):

        # The default handler printing to stdout/stderr:
        my_handler_stream = logging.StreamHandler()
        
        # Get logging level to be set
        logging_level_to_set = "DEBUG"
        print(f"Apply logging level {logging_level_to_set}")
        
        my_handler_stream.setLevel(logging_level_to_set)
        self.__my_logger.setLevel(logging_level_to_set)

        # For reference for formatting, see: https://docs.python.org/3/library/logging.html#logrecord-attributes
        #
        # Using ';' to produce CSV, and surrounding the message with '"' for the same reason.
        # This will not work as wanted if the "message" string contains double quotes,
        # which is the case with some Flask printouts. However, both Excel and LibreOffice 
        # seemed to survive opening such a CSV file.
        my_formatter = logging.Formatter(f'%(asctime)s; %(levelno)s; %(levelname)-8s; %(module)s; %(funcName)s(...); "%(message)s"')
        
        # Set formatters and handlers
        my_handler_stream.setFormatter(my_formatter)
        self.__my_logger.addHandler(my_handler_stream)


    def __setup_kafka_consumer(self) -> kafka.KafkaConsumer:

        host_and_port = f"{self.__env_variables[mycode.constants.ENV_INPUTDATABROKER_HOST]}:{self.__env_variables[mycode.constants.ENV_INPUTDATABROKER_PORT]}"
        topic = self.__env_variables[mycode.constants.ENV_INPUTDATABROKER_TOPIC]
        group_id = self.__env_variables[mycode.constants.ENV_INPUTDATABROKER_GROUP_ID]

        self.__my_logger.info(f"Now creating Kafka consumer for '{host_and_port}'; topic: '{topic}'; group ID: '{group_id}'")

        consumer = kafka.KafkaConsumer(
                topic,
                api_version = (2,5,0),
                bootstrap_servers = host_and_port,
                auto_offset_reset = "latest",
                #auto_offset_reset = "earliest",
                enable_auto_commit = False,
                value_deserializer = lambda v: json.loads(v.decode('utf-8')),
                group_id = group_id
            )

        while_counter = 0
        while while_counter <= 10:
            while_counter = while_counter + 1
            
            # Must poll at least once for assignment to complete (!)
            consumer.poll(timeout_ms=1000)

            # Checking assigned partitions in case of problems subscribing
            partitions = consumer.assignment()

            if len(partitions) < 1:
                self.__my_logger.warning(f"No partitions! Maybe this client will not work? Attempt {while_counter}")
                time.sleep(2)
            else:
                a = 0
                for p in partitions:
                    a = a + 1
                    self.__my_logger.debug(f"Partition {a}: topic='{p.topic}', partition: {p.partition}")
                return consumer

        raise Exception("Partition assignment failed after many attempts!")



    def __is_kafka_configured(self) -> bool:
        """
        Possible results:
        - true/false
        - error (if inconsistent config)
        """

        # Get config values
        is_host = self.__exists_and_not_empty_in_dict(self.__env_variables, mycode.constants.ENV_INPUTDATABROKER_HOST)
        is_port = self.__exists_and_not_empty_in_dict(self.__env_variables, mycode.constants.ENV_INPUTDATABROKER_PORT)
        is_topic = self.__exists_and_not_empty_in_dict(self.__env_variables, mycode.constants.ENV_INPUTDATABROKER_TOPIC)
        is_group_id = self.__exists_and_not_empty_in_dict(self.__env_variables, mycode.constants.ENV_INPUTDATABROKER_GROUP_ID)

        # Even the consumer group is obligatory now that this app must not do any "load balancing" with other apps

        is_everything_configured = is_host and is_port and is_topic and is_group_id
        is_something_configured = is_host or is_port or is_topic or is_group_id

        if is_something_configured != is_everything_configured:
            raise Exception("Inconsistent input data broker configuration; must be all or nothing configured")
        
        return is_everything_configured


    def __exists_and_not_empty_in_dict(self, my_dict: dict[str, str], key: str) -> bool:
        if key in my_dict:
            return my_dict[key] != None and my_dict[key] != ""
        else:
            return False


    def __get_build_info(self):
        """ Gets build information if available. """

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
        