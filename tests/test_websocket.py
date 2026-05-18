import pytest
from anyio import WouldBlock
from starlette.websockets import WebSocketDisconnect


def test_connect_to_room_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        event = websocket.receive_json()

        assert event == {"type": "user_joined", "room_id": "python", "username": "alice"}


def test_blank_username_closes_connection_with_1008(client):
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/ws/rooms/python?username=%20%20%20"):
            pass

    assert exc_info.value.code == 1008


def test_send_message_and_receive_response(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "Всем привет"})
        message = websocket.receive_json()

        assert message == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_in_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()
            bob.receive_json()

            alice.send_json({"type": "message", "text": "hello"})
            alice_message = alice.receive_json()
            bob_message = bob.receive_json()

            assert alice_message == bob_message
            assert bob_message["text"] == "hello"
            assert bob_message["username"] == "alice"


def test_users_from_different_rooms_do_not_receive_foreign_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/js?username=bob") as bob:
            bob.receive_json()

            alice.send_json({"type": "message", "text": "only python room"})
            message = alice.receive_json()

            assert message["room_id"] == "python"
            with pytest.raises(WouldBlock):
                bob._send_rx.receive_nowait()


def test_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "x" * 301})
        event = websocket.receive_json()

        assert event == {"type": "error", "detail": "Message is too long"}


def test_user_is_removed_from_room_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        response = client.get("/rooms/python/users")
        assert response.json() == {"room_id": "python", "users": ["alice"]}

    response = client.get("/rooms/python/users")
    assert response.json() == {"room_id": "python", "users": []}
