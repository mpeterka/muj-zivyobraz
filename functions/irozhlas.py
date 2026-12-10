import logging
import xml.etree.ElementTree as ElementTree

import requests

# Titulní strana vrací robotům JS výzvu; RSS obsahuje stejné titulky bez ní.
URL = 'https://www.irozhlas.cz/rss/irozhlas'
HEADERS = {'User-Agent': 'zivyobraz-bot/1.0 (+https://zivyobraz.eu) Python-requests'}
COUNT = 5
logger = logging.getLogger(__name__)


def get_irozhlas_values():
    """Nejnovější titulky iROZHLAS.cz; při chybě zachová předchozí hodnotu."""
    try:
        response = requests.get(URL, headers=HEADERS, timeout=15)
        response.raise_for_status()
        channel = ElementTree.fromstring(response.content).find('channel')
        if channel is None:
            raise ValueError('RSS nemá element channel')
        titles = []
        for item in channel.iterfind('item'):
            title = ' '.join((item.findtext('title') or '').split())
            if title and title not in titles:
                titles.append(title)
            if len(titles) == COUNT:
                break
        if not titles:
            raise ValueError('RSS neobsahuje titulky')
        return {'irozhlas': '\n\n'.join(titles)}
    except (requests.exceptions.RequestException, ElementTree.ParseError, ValueError) as error:
        logger.warning('Titulky iROZHLAS se nenačetly: %s', error)
        return {}


if __name__ == '__main__':
    print(get_irozhlas_values())
