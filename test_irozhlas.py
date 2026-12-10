import unittest
from unittest.mock import Mock, patch

import requests

from functions import irozhlas


def item(title):
    return f'<item><title>{title}</title><link>https://www.irozhlas.cz/x</link></item>'


class IrozhlasTest(unittest.TestCase):
    def response(self, body):
        response = Mock()
        response.content = body.encode('utf-8')
        return response

    @patch.object(irozhlas.requests, 'get')
    def test_first_five_unique_titles(self, get):
        items = [item('První  zpráva\n o &quot;něčem&quot;'), item('Druhá'), item('Druhá'), item(''),
                 item('Třetí'), item('Čtvrtá'), item('Pátá'), item('Šestá')]
        get.return_value = self.response(
            '<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel>'
            '<title>iROZHLAS.cz</title>' + ''.join(items) + '</channel></rss>')
        self.assertEqual(irozhlas.get_irozhlas_values(), {
            'irozhlas': 'První zpráva o "něčem"\n\nDruhá\n\nTřetí\n\nČtvrtá\n\nPátá'})

    @patch.object(irozhlas.requests, 'get')
    def test_failure_keeps_previous_value(self, get):
        for body in ('<!DOCTYPE html><html><title>Ještě zbývá jeden krok', '<rss><channel></channel></rss>', '<rss/>'):
            with self.subTest(body=body):
                get.return_value = self.response(body)
                with self.assertLogs(irozhlas.logger, level='WARNING'):
                    self.assertEqual(irozhlas.get_irozhlas_values(), {})
        get.side_effect = requests.RequestException('offline')
        with self.assertLogs(irozhlas.logger, level='WARNING'):
            self.assertEqual(irozhlas.get_irozhlas_values(), {})


if __name__ == '__main__':
    unittest.main()
