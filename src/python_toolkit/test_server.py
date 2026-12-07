import json
import os
import socket
import threading

import pytest
import zmq

import server


@pytest.fixture
def client(monkeypatch):
    # XRgonomics() opens the bundled poses.db relative to the working directory
    monkeypatch.chdir(os.path.dirname(os.path.abspath(__file__)))
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        address = 'tcp://127.0.0.1:{}'.format(s.getsockname()[1])
    threading.Thread(target=server.main, args=(address,), daemon=True).start()
    req = zmq.Context.instance().socket(zmq.REQ)
    req.setsockopt(zmq.RCVTIMEO, 30000)
    req.setsockopt(zmq.LINGER, 0)
    req.connect(address)
    yield lambda *frames: (req.send_multipart([f.encode('utf-8') for f in frames]), json.loads(req.recv()))[1]
    req.close()


@pytest.mark.parametrize(
    'frames',
    [
        ('X',),
        ('C', 'not json'),
        ('P', json.dumps({'x': 500.0, 'y': 0.0, 'z': 0.0, 'metric': 'rula'})),
        ('O', json.dumps({'polygon': [0.0] * 5})),
        ('A', json.dumps({'armProperLength': 33.0, 'forearmHandLength': 46.0, 'voxelSideLength': 0.0})),
        ('A', json.dumps({'armProperLength': 33.0, 'forearmHandLength': 46.0, 'voxelSideLength': '../x'})),
    ],
)
def test_invalid_request_gets_error_reply_and_server_keeps_running(client, frames):
    assert 'error' in client(*frames)
    assert client('L')['min_x'] == -10.0


def test_voxel_request(client):
    reply = client('C', json.dumps({'metric': 'consumed_endurance', 'constraints': []}))
    assert len(reply) == 863
