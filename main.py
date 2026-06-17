from http.server import HTTPServer, BaseHTTPRequestHandler
import json

# Хранилище данных в памяти сервера
users = {}    # phone: {"password": pass, "username": user, "nickname": nick}
chats = []    # [{"id": 1, "user1": phone, "user2": phone}]
messages = [] # [{"chat_id": 1, "sender": phone, "text": text}]

class MessengerServer(BaseHTTPRequestHandler):
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def response_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_GET(self):
        from urllib.parse import urlparse, parse_qs
        query = parse_qs(urlparse(self.path).query)

        if "/api/get-chats" in self.path:
            phone = query.get("phone", [""])[0]
            user_chats = []
            for c in chats:
                if c["user1"] == phone or c["user2"] == phone:
                    companion_phone = c["user2"] if c["user1"] == phone else c["user1"]
                    companion_info = users.get(companion_phone, {"username": companion_phone, "nickname": "user"})
                    user_chats.append({
                        "id": c["id"],
                        "phone": companion_phone,
                        "username": companion_info["username"],
                        "nickname": companion_info["nickname"]
                    })
            self.response_json(200, {"chats": user_chats})
            return

        if "/api/get-messages" in self.path:
            chat_id = int(query.get("chat_id", [0])[0])
            chat_messages = [m for m in messages if m["chat_id"] == chat_id]
            self.response_json(200, {"messages": chat_messages})
            return

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        data = json.loads(self.rfile.read(content_length).decode('utf-8'))

        if self.path == "/api/login":
            phone = data.get("phone")
            password = data.get("password")
            username = data.get("username")
            nickname = data.get("nickname")

            if phone in users:
                if users[phone]["password"] != password:
                    self.response_json(400, {"status": "error", "message": "Неверный пароль!"})
                    return
            else:
                users[phone] = {"password": password, "username": username, "nickname": nickname}
            
            self.response_json(200, {"status": "success", "user": users[phone]})
            return

        if self.path == "/api/create-chat":
            user1 = data.get("user1")
            user2 = data.get("user2")

            if user2 not in users:
                self.response_json(404, {"status": "error", "message": "Этот чел ещё не зарегистрирован в ASA!"})
                return

            for c in chats:
                if (c["user1"] == user1 and c["user2"] == user2) or (c["user1"] == user2 and c["user2"] == user1):
                    self.response_json(200, {"status": "exists", "chat_id": c["id"]})
                    return

            chat_id = len(chats) + 1
            chats.append({"id": chat_id, "user1": user1, "user2": user2})
            self.response_json(200, {"status": "success", "chat_id": chat_id})
            return

        if self.path == "/api/send-message":
            chat_id = int(data.get("chat_id"))
            sender = data.get("sender")
            text = data.get("text")
            messages.append({"chat_id": chat_id, "sender": sender, "text": text})
            self.response_json(200, {"status": "sent"})
            return

        if self.path == "/api/update-profile":
            phone = data
            ("phone")
            new_name = data.get("username")
            new_nick = data.get("nickname")
            if phone in users:
                users[phone]["username"] = new_name
                users[phone]["nickname"] = new_nick
                self.response_json(200, {"status": "updated"})
            else:
                self.response_json(400, {"status": "error"})
            return

server_address = ('', 8000)
httpd = HTTPServer(server_address, MessengerServer)
print("Сервер запущен на http://localhost:8000")
httpd.serve_forever()