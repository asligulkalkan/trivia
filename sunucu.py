import socket
import threading
import time

questions = [
    ("What is the capital of France?", "Paris"),
    ("What is 2 + 2?", "4"),
    ("What is the capital of Germany?", "Berlin"),
]

player_scores = {"player1": 0, "player2": 0}
players = []
player_names = []
current_question = 0
lock = threading.Lock()


def handle_client(client_socket, player_name):
    global current_question
    while current_question < len(questions):
        question, answer = questions[current_question]
        try:
            client_socket.send(f"question:{question}".encode('utf-8'))
            response = client_socket.recv(1024).decode('utf-8').strip()
            with lock:
                if response.lower() == answer.lower():
                    player_scores[player_name] += 1
            with lock:
                current_question += 1
                if current_question >= len(questions):
                    break
            time.sleep(1)
        except:
            break
    client_socket.close()
    if len(players) == 2:
        announce_winner()


def announce_winner():
    winner = "Tie"
    if player_scores["player1"] > player_scores["player2"]:
        winner = "Player 1 wins!"
    elif player_scores["player2"] > player_scores["player1"]:
        winner = "Player 2 wins!"
    else:
        winner = "It's a tie!"

    for player in players:
        try:
            player.send(f"Game over! {winner}".encode('utf-8'))
        except OSError:
            pass
        finally:
            player.close()


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('192.168.43.4', 12346))
    server.listen(2)
    print("Server listening on port 12346")

    while len(players) < 2:
        client_socket, addr = server.accept()
        player_name = f"player{len(players) + 1}"
        players.append(client_socket)
        player_names.append(player_name)
        print(f"Accepted connection from {addr} as {player_name}")
        client_handler = threading.Thread(target=handle_client, args=(client_socket, player_name))
        client_handler.start()


start_server()
