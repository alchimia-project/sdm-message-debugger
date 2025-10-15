"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

import unittest

import mycode.database_url_builder


class Test_DatabaseUrlBuilder(unittest.TestCase):
    """ Unit test """

    def __init__(self, methodName = "runTest"):
        super().__init__(methodName)


    def test_empty_env_vars(self):
        """ An empty config should default to SQLite """

        test_object = self.__get_test_object()
        url = test_object.build_database_url_with_credentials(env_variables={})

        # Not bothering to resolve the cwd of the app so assert only start and end
        self.assertTrue(url.startswith("sqlite:///"))
        self.assertTrue(url.endswith("dev.db"))


    def test_neg_inconsistent_config(self):
        """ Some config items missing """

        test_object = self.__get_test_object()

        try:
            test_object.build_database_url_with_credentials(env_variables={
                "DB_NAME": "foobar"
                })
            exception_thrown = False
        except Exception as e:
            self.assertEqual("Inconsistent database configuration", str(e))
            exception_thrown = True

        self.assertTrue(exception_thrown)


    def test_mysql(self):
        """ Logically valid MySQL config """

        test_object = self.__get_test_object()

        self.assertEqual(
            "mysql+mysqldb://myuser:mypwd@foo.bar:123/somedb",
            test_object.build_database_url_with_credentials(env_variables={
                "DB_HOST": "foo.bar",
                "DB_PORT": "123",
                "DB_NAME": "somedb",
                "DB_USERNAME": "myuser",
                "DB_PASSWORD": "mypwd"
                }))


    def __get_test_object(self):
        """ Reusable method in case the instantion gets more complicated """
        return mycode.database_url_builder.DatabaseUrlBuilder()
