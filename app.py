import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

page = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
board = [""] * 9
lines = [(0,1,2), (3,4,5), (6,7,8),  # rows
         (0,3,6), (1,4,7), (2,5,8),  # columns
         (0,4,8), (2,4,6)]           # diagonals


def player():
    return "X" if board.count("X") == board.count("O") else "O"


def result():
    for a, b, c in lines:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a] + " wins!"
    if "" not in board:
        return "It's a draw!"
    return ""


def turn():
    """Player to move, the winner after the game, or "" for a draw."""
    outcome = result()
    if outcome:
        return outcome[0] if outcome[0] in "XO" else ""
    return player()


def move(choice):
    if choice == "reset":
        board[:] = [""] * 9
    elif choice in list("012345678") and not result():
        position = int(choice)
        if not board[position]:
            board[position] = player()


class Game(BaseHTTPRequestHandler):
    def do_GET(self):
        status = result() or player() + "'s turn"
        cells = ""
        for i, mark in enumerate(board):
            disabled = "disabled" if mark or result() else ""
            cells += (f'<button name="move" value="{i}" class="{mark}" '
                      f'aria-label="Square {i+1} {mark}" {disabled}>{mark}</button>')
        html = (page.replace("{{status}}", status)
                    .replace("{{cells}}", cells)
                    .replace("{{turn}}", turn()))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(html.encode())

    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"])).decode()
        move(parse_qs(data).get("move", [""])[0])
        # Redirect so refreshing the page won't repeat the move.
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"

    with HTTPServer((host, port), Game) as server:
        print(f"Server running on port {port}")
        server.serve_forever()