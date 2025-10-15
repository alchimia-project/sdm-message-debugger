"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

import unittest

import mycode.backend.database.table_name_manager


class Test_DatabaseUrlBuilder(unittest.TestCase):
    """ Unit test """

    def __init__(self, methodName = "runTest"):
        super().__init__(methodName)


    def test_populate_and_get_list(self):
        
        test_object = self.__get_test_object()
        
        # 1) 1 item
        test_object.populate("hello")
        self.assertEqual(["hello"], test_object.get_list())

        # 2) Many items
        test_object.populate("foo;bar;foobar")
        self.assertEqual(["foo", "bar", "foobar"], test_object.get_list())

        # 3) No items
        test_object.populate("")
        self.assertEqual([], test_object.get_list())


    def test_get_at(self):
        
        test_object = self.__get_test_object()
        test_object.populate("hello;world")

        self.assertEqual(
            "hello",
            test_object.get_at("0")
        )
        self.assertEqual(
            "world",
            test_object.get_at("1")
        )


    def test_neg_get_at_out_of_range(self):
        
        test_object = self.__get_test_object()
        test_object.populate("hello")

        try:
            test_object.get_at("1")
            exception_thrown = False
        except:
            exception_thrown = True

        self.assertTrue(exception_thrown)


    def test_neg_get_at_not_numeric(self):
        
        test_object = self.__get_test_object()
        test_object.populate("hello")

        try:
            test_object.get_at("sdfsd")
            exception_thrown = False
        except:
            exception_thrown = True

        self.assertTrue(exception_thrown)


    def __get_test_object(self):
        """ Reusable method in case the instantiation changes. """
        return mycode.backend.database.table_name_manager.TableNameManager()
    