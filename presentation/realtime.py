 
from flask_socketio import SocketIO

# async_mode="threading" + simple-websocket = WebSocket real sin eventlet/gevent.
socketio = SocketIO(async_mode="threading")

_connected = set()


class SocketIONotifier:
     
    def publish(self, event, payload):
        socketio.emit(event, payload)


@socketio.on("connect")
def on_connect():
    from flask import request
    _connected.add(request.sid)
    socketio.emit("viewers", {"count": len(_connected)})


@socketio.on("disconnect")
def on_disconnect(*_):
    from flask import request
    _connected.discard(request.sid)
    socketio.emit("viewers", {"count": len(_connected)})
