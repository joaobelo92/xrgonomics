import zmq
# import base64
# import numpy as np
# import time
# import cv2
import arm_position
import json
import math
import traceback


def handle_request(toolkit, request):
    """
    Process one multipart request and return the toolkit for the next request and the reply object.
    Raises on invalid input; main() turns the exception into an error reply.
    """
    operation = request[0].decode('utf-8')
    # first part of the request encodes operation
    # if operation == 'F':
    #     frame_byte = base64.b64decode(request[1])
    #
    #     img_arr = np.frombuffer(frame_byte, np.uint8)
    #     # reshape with correct dimensions
    #     img = img_arr.reshape((480, 640, 4), order='C')
    #     # remove alpha channel
    #     img_rgb = img[:, :, :3]
    #     img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    #     img_bgr = cv2.flip(img_bgr, 0)
    #     cv2.imshow("image", img_bgr)
    #     cv2.waitKey(1)
    #
    #     print('Received request, time: {}'.format(time.time() - since))
    #
    #     socket.send(b'Image data')
    if operation == 'C':
        req = json.loads(request[1])
        return toolkit, toolkit.get_voxels_constrained(req['metric'], req['constraints'])
    elif operation == 'P':
        req = json.loads(request[1])
        return toolkit, toolkit.get_voxel_poses(req['x'], req['y'], req['z'], req['metric'])
    elif operation == 'L':
        return toolkit, toolkit.get_interaction_space_limits()
    elif operation == 'O':
        req = json.loads(request[1])
        return toolkit, toolkit.optimal_position_in_polygon(req['polygon'])
    elif operation == 'A':
        req = json.loads(request[1])
        arm, forearm, spacing = (float(req[key]) for key in ('armProperLength', 'forearmHandLength', 'voxelSideLength'))
        # the values name the database file, and a voxel size near 0 never finishes building the interaction space
        if not (0 < arm < math.inf and 0 < forearm < math.inf and 1 <= spacing < math.inf):
            raise ValueError('Arm lengths must be positive and the voxel size at least 1 cm')
        toolkit = arm_position.XRgonomics('{:.2f}_{:.2f}_{}.db'.format(arm, forearm, spacing), arm, forearm, spacing)
        return toolkit, toolkit.get_voxels_constrained('consumed_endurance', [])
    elif operation == 'D':
        toolkit = arm_position.XRgonomics()
        return toolkit, toolkit.get_voxels_constrained('consumed_endurance', [])
    raise ValueError('Unknown operation {!r}'.format(operation))


def main(address='tcp://*:5555'):
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind(address)

    toolkit = arm_position.XRgonomics()

    while True:
        request = socket.recv_multipart()
        try:
            toolkit, reply = handle_request(toolkit, request)
        except Exception as e:
            # a REP socket must answer every request, otherwise the client blocks forever
            traceback.print_exc()
            reply = {'error': '{}: {}'.format(type(e).__name__, e)}
        socket.send(json.dumps(reply).encode('utf-8'))


if __name__ == '__main__':
    main()
