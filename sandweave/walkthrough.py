"""Run a bounded specimen workflow through the same HTTP station as the workbench."""
import argparse
import json
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .archive_db import Database
from .assets import ROOT
from .server import Station


def specimen(name):
    return (ROOT / 'specimens' / (name + '.swm')).read_bytes()


def wire(data):
    return b64encode(data).decode('ascii')


def post(url, name, **fields):
    request = Request(url + '/api/' + name, data=json.dumps(fields).encode(),
                      headers={'Content-Type': 'application/json'})
    try:
        response = urlopen(request, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        data = response.read()
        if 'application/json' in response.headers['Content-Type']:
            data = json.loads(data)
        return response.status, data


def checked(url, name, **fields):
    status, result = post(url, name, **fields)
    if status != 200:
        raise RuntimeError(f'{name}: {status} {result}')
    return result


def rejected(url, name, code, **fields):
    status, result = post(url, name, **fields)
    if status < 400 or result['error']['code'] != code:
        raise RuntimeError(f'{name}: {status} {result}; expected {code}')
    return code


def demo(url, name):
    north = specimen('north')
    good = wire(north)
    repeat = wire(specimen('repeat'))
    bad = wire(specimen('clipped'))
    area = {'x':-4, 'y':12, 'w':4, 'h':2}
    if name == 'mint':
        source = json.loads((ROOT / 'specimens/north.json').read_bytes())
        product = checked(url, 'mint', source=source, mode='flat')
        result = checked(url, 'inspect', wire=wire(product))
        assert result['rows'] == source['rows'] and result['flat_rows'] == 6
        return {'bytes':len(product), 'reject':rejected(url, 'mint', 'grid_shape', source={**source, 'rows':[]}, mode='auto')}
    if name == 'inspect':
        result = checked(url, 'inspect', wire=good)
        assert result['counts'] == {'measured':31, 'masked':6, 'unknown':11}
        return {'counts':result['counts'], 'reject':rejected(url, 'inspect', 'truncated', wire=bad)}
    if name == 'point':
        result = checked(url, 'point', wire=good, x=-4, y=12)
        assert result['status'] == 'measured' and result['value'] == 0
        masked = checked(url, 'point', wire=good, x=0, y=12)
        assert masked['status'] == 'masked'
        return {'point':result, 'reject':rejected(url, 'point', 'outside_view', wire=good, x=4, y=12)}
    if name == 'gaps':
        result = checked(url, 'gaps', wire=good, y=13)
        assert result['intervals'] == [[-3,-2]]
        return {**result, 'reject':rejected(url, 'gaps', 'outside_view', wire=good, y=18)}
    if name == 'coverage':
        result = checked(url, 'coverage', wire=good, area=area, threshold=80)
        assert result['counts'] == {'measured':4, 'unknown':3, 'masked':1} and result['verdict'] == 'rescan'
        masked = checked(url, 'coverage', wire=good, area={'x':0,'y':12,'w':1,'h':2}, threshold=0)
        assert masked['verdict'] == 'masked'
        return {**result, 'boundary':masked['verdict']}
    if name == 'compare':
        result = checked(url, 'compare', left=good, right=repeat, tolerance=4)
        assert result['counts']['over_limit'] == 1 and result['counts']['changed_state'] == 2
        return {**result['counts'], 'reject':rejected(url, 'compare', 'truncated', left=good, right=bad, tolerance=4)}
    if name == 'crop':
        product = checked(url, 'crop', wire=good, area=area, mode='runs')
        parsed = checked(url, 'inspect', wire=wire(product))
        assert parsed['excerpt'] and parsed['view'] == area and parsed['rows'][0] == [0,None,None,7]
        return {'view':parsed['view'], 'reject':rejected(url, 'publish', 'excerpt', wire=wire(product), expected=0)}
    first = checked(url, 'publish', wire=good, expected=0)
    assert first['receipt']['digest'] == sha256(north).hexdigest()
    if name == 'publish':
        repeated = checked(url, 'publish', wire=good, expected=0)
        assert repeated['repeated'] and repeated['receipt'] == first['receipt']
        rejected(url, 'publish', 'truncated', wire=bad, expected=1)
        second = checked(url, 'publish', wire=repeat, expected=1)
        return {'repeated':repeated['repeated'], 'current':second['receipt']['revision']}
    if name == 'recall':
        result = checked(url, 'recall', digest=first['receipt']['digest'])
        assert result == north
        return {'bytes':len(result), 'reject':rejected(url, 'recall', 'absent', digest='0'*64)}
    if name == 'history':
        rejected(url, 'publish', 'handover_conflict', wire=repeat, expected=0)
        checked(url, 'publish', wire=repeat, expected=1)
        result = checked(url, 'history', panel='NORTH-M', before=2147483648)
        assert result['current'] == 3 and [r['revision'] for r in result['records']] == [3,1]
        return {'current':3, 'revisions':[3,1], 'reject':'handover_conflict'}
    raise ValueError(name)


def main():
    choices = ('mint','inspect','point','gaps','coverage','compare','crop','publish','recall','history')
    parser = argparse.ArgumentParser(description='用公开样件走查砂纹工位')
    parser.add_argument('workflow', choices=choices)
    args = parser.parse_args()
    with TemporaryDirectory(prefix='sandweave-') as temp:
        with Station(('127.0.0.1', 0), Database(Path(temp) / 'impressions.sqlite')) as server:
            thread = Thread(target=server.serve_forever, kwargs={'poll_interval':0.03}, daemon=True)
            thread.start()
            try:
                print(json.dumps(demo(f'http://127.0.0.1:{server.server_port}',args.workflow),ensure_ascii=False))
            finally:
                server.shutdown()
                thread.join()


if __name__ == '__main__':
    main()
