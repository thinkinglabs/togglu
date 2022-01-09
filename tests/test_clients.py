
import unittest

from togglu.client import Client


class ClientTestCase(unittest.TestCase):

    def test_clients_having_the_same_fields_are_equal(self):
        self.assertEqual(Client('123', 'aClient'), Client('123', 'aClient'))

    def test_client_and_aclass_are_not_equal(self):
        self.assertNotEqual(Client('123', 'aClient'), AClass('123', 'aClient'))


class AClass():

    def __init__(self, id, name):
        self.id = id
        self.name = name


if __name__ == '__main__':
    unittest.main()
