import socket
import threading
import tkinter as tk
from tkinter import simpledialog

def connect_to_server():
    global client
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(('192.168.43.4', 12346))
    threading.Thread(target=receive_messages).start()

def receive_messages():
    global current_question
    while True:
        try:
            message = client.recv(1024).decode('utf-8')
            if message.startswith("question:"):
                question = message.split("question:")[1]
                question_label.config(text=question)
                answer_button.config(state=tk.NORMAL)
            elif message.startswith("Game over!"):
                game_over_label.config(text=message)
                answer_button.config(state=tk.DISABLED)
                break
        except:
            break
    client.close()

def send_answer():
    answer = simpledialog.askstring("Input", "Your answer:")
    try:
        client.send(answer.encode('utf-8'))
    except:
        pass
    answer_button.config(state=tk.DISABLED)

root = tk.Tk()
root.title("Trivia Game")

question_label = tk.Label(root, text="Waiting for question...")
question_label.pack()

answer_button = tk.Button(root, text="Answer", command=send_answer, state=tk.DISABLED)
answer_button.pack()

game_over_label = tk.Label(root, text="")
game_over_label.pack()

connect_to_server()
root.mainloop()