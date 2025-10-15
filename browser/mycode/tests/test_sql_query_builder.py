"""
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto
"""

import unittest

import mycode.backend.database.sql_query_builder


class Test_SqlQueryBuilder(unittest.TestCase):
    """ Unit test """

    def __init__(self, methodName = "runTest"):
        super().__init__(methodName)


    def test_neg_invalid_table(self):
        """ Invalid table name """
        
        exception = None
        
        try:
            mycode.backend.database.sql_query_builder.SqlQueryBuilder(table_name="f f")
        except Exception as e:
            exception = e

        self.assertIsNotNone(exception)
        self.assertEqual("Illegal input string (characters or length)", str(exception))


    def test_neg_invalid_param_str(self):
        """
        Test parameter value validation.
        Assuming the same validation logic is called in all methods.
        """

        test_object = self.__get_test_object()
        exception = None
        
        try:
            test_object.build_get_all_column_values("xy z")
        except Exception as e:
            exception = e

        self.assertIsNotNone(exception)
        self.assertEqual("Illegal input string (characters or length)", str(exception))


    def test_neg_invalid_param_int(self):
        """
        Test parameter value validation.
        Assuming the same validation logic is called in all methods.
        """

        test_object = self.__get_test_object()
        exception = None
        
        try:
            test_object.build_get_type_counts(process="foo", heat="not_int")
        except Exception as e:
            exception = e

        self.assertIsNotNone(exception)
        self.assertEqual("invalid literal for int() with base 10: 'not_int'", str(exception))


    def test_map_empty_value(self):
        """
        Test mapping an empty value from the respective constant.
        Assuming the same logic is applied in all methods.
        """

        test_object = self.__get_test_object()
        result = test_object.build_get_all_column_values(
            column="aaa", filter_column="klm", filter_value="__empty"
            )
        
        self.assertEqual(
            'select distinct aaa from my_table where klm = "" or klm is null order by aaa asc;',
            result
            )


    def test_build_get_all_column_values_neg_invalid_param(self):
        """ Test build_get_all_column_values() with invalid parameter """

        test_object = self.__get_test_object()
        ex_thrown = False
        
        try:
            test_object.build_get_all_column_values("xyz", "invalid")
        except:
            ex_thrown = True

        self.assertTrue(ex_thrown, "Exception expected")


    def test_build_get_all_column_values(self):
        """ Test build_get_all_column_values() """

        test_object = self.__get_test_object()

        # Ascending (default); no filter
        result_asc = test_object.build_get_all_column_values(column="xyz")
        self.assertEqual(
            "select distinct xyz from my_table order by xyz asc;",
            result_asc
            )

        # Descending; no filter
        result_desc = test_object.build_get_all_column_values(column="foo", order="desc")
        self.assertEqual(
            "select distinct foo from my_table order by foo desc;",
            result_desc
            )
        
        # With filter
        result_with_filter = test_object.build_get_all_column_values(
            column="abc", order="desc", filter_column="hij", filter_value="foobar"
            )
        self.assertEqual(
            'select distinct abc from my_table where hij = "foobar" order by abc desc;',
            result_with_filter
            )
        
        # With filter; empty value
        result_with_filter = test_object.build_get_all_column_values(
            column="abc", order="desc", filter_column="ght", filter_value="__empty"
            )
        self.assertEqual(
            'select distinct abc from my_table where ght = "" or ght is null order by abc desc;',
            result_with_filter
            )


    def test_build_get_type_counts(self):
        """ Test build_get_type_counts() """

        test_obj = self.__get_test_object()

        self.assertEqual(
            "select type, count(type) as mycount from my_table where processName = 'foo1' and heatNumber = 491 group by type",
            test_obj.build_get_type_counts(process="foo1", heat=491)
        )


    def test_build_get_oldest_or_newest(self):
        """ Test build_get_oldest_or_newest() """
        
        test_object = self.__get_test_object()

        # No filter
        query_no_filter = test_object.build_get_oldest_or_newest(
            timefield="sometime", process="sdf", heat=9900, order="asc", limit=4
            )
        self.assertMultiLineEqual(
            "select myRecordId, sometime, type\nfrom my_table\nwhere processName = 'sdf' and heatNumber = 9900\norder by sometime asc limit 4;",
            query_no_filter
            )
        
        # With filter
        query_with_filter = test_object.build_get_oldest_or_newest(
            timefield="sometime", process="sdf", heat=123, order="desc", limit=1, filter_column="rtu", filter_value="uuu"
            )
        self.assertMultiLineEqual(
            "select myRecordId, sometime, type\nfrom my_table\nwhere processName = 'sdf' and heatNumber = 123 and rtu = 'uuu'\norder by sometime desc limit 1;",
            query_with_filter
            )


    def test_build_get_oldest_or_newest_neg_invalid_order(self):
        """ Test build_get_oldest_or_newest() with invalid order param """

        test_object = self.__get_test_object()
        exception = None
        
        try:
            test_object.build_get_oldest_or_newest(timefield="sometime", process="sdf", heat=123, order="invalid", limit=1)
        except Exception as e:
            exception = e

        self.assertIsNotNone(exception)
        self.assertEqual("Invalid order parameter", str(exception))


    def __get_test_object(self):
        """ Reusable method in case the object instantation is modified later """
        return mycode.backend.database.sql_query_builder.SqlQueryBuilder(table_name="my_table")
    