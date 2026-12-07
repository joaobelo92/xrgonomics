using System;
using System.Collections.Concurrent;
using System.Text;
using System.Threading;
using NetMQ;
using NetMQ.Sockets;

public class PythonNetworking
{
    // A request queued for the NetMQ thread. Coroutines wait for IsDone and then read Result.
    public class Request
    {
        public readonly string Endpoint;
        public readonly string Payload;
        private volatile string _result;

        public Request(string endpoint, string payload)
        {
            Endpoint = endpoint;
            Payload = payload;
        }

        public bool IsDone => _result != null;
        public string Result => _result;

        public void Complete(string result)
        {
            _result = result;
        }
    }

    private static readonly TimeSpan PollInterval = TimeSpan.FromMilliseconds(100);

    // all socket calls happen on the NetMQ thread, since NetMQ sockets are not thread-safe
    private readonly BlockingCollection<Request> _requests = new BlockingCollection<Request>();
    private readonly bool _sendWebCamFeed;
    private volatile bool _clientStopped;
    private volatile byte[] _frame;

    public PythonNetworking(bool sendWebCamFeed)
    {
        _sendWebCamFeed = sendWebCamFeed;
        // background thread, so a pending request never keeps the process alive
        var clientThread = new Thread(NetMQClient) {IsBackground = true};
        clientThread.Start();
    }

    public void StopClient()
    {
        _clientStopped = true;
    }

    public void SetFrame(byte[] currFrame)
    {
        _frame = currFrame;
    }

    // Requests are sent one at a time in the order they are made; each caller reads its own result.
    public Request PerformRequest(string endpoint, string request)
    {
        var pending = new Request(endpoint, request);
        _requests.Add(pending);
        return pending;
    }

    // ReSharper disable once InconsistentNaming
    private void NetMQClient()
    {
        AsyncIO.ForceDotNet.Force();

        using (var requestSocket = new RequestSocket())
        {
            // "tcp://192.168.0.104:5555"
            requestSocket.Connect("tcp://127.0.0.1:5555");

            while (!_clientStopped)
            {
                var frame = _frame;
                var sendFrame = _sendWebCamFeed && frame != null;
                // block until a request arrives instead of spinning; wake up regularly to check _clientStopped
                if (!_requests.TryTake(out var request, sendFrame ? TimeSpan.Zero : PollInterval))
                {
                    if (!sendFrame) continue;
                    request = new Request("F", Convert.ToBase64String(frame));
                }

                if (request.Payload == null)
                {
                    requestSocket.SendFrame(request.Endpoint);
                }
                else
                {
                    requestSocket.SendMoreFrame(request.Endpoint);
                    requestSocket.SendFrame(request.Payload);
                }

                byte[] msg;
                while (!requestSocket.TryReceiveFrameBytes(PollInterval, out msg))
                {
                    if (_clientStopped) break;
                }

                if (msg != null) request.Complete(Encoding.UTF8.GetString(msg));
            }
        }

        // do not block: a socket closed while waiting for a reply would otherwise stall shutdown
        NetMQConfig.Cleanup(false);
    }

/*
    private Texture ByteArrayToTexture(IEnumerable<int> data)
    {
        // StreamReader reader = new StreamReader("Assets/img.json");
        // Client.ImgObject img = JsonUtility.FromJson<Client.ImgObject>(reader.ReadToEnd());
        //
        // reader.Close();

        byte[] image = new byte[640 * 480];
        int i = 0;
        foreach (int val in data) {
            image[i++] = (byte) val;
        }

        Texture2D tex = new Texture2D(640, 480, TextureFormat.R8, false);
        return tex;
    }
*/

}
