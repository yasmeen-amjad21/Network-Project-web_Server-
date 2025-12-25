from socket import *
import os
import hashlib
import urllib.parse
import secrets

serverPort = 8099

sessions = {}

# create TCP welcoming socket
serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
serverSocket.bind(('', serverPort))
serverSocket.listen(50)
print('The server is ready to receive on port', serverPort)
def Redirect_307(location):
    connectionSocket.send("HTTP/1.1 307 Temporary Redirect\r\n".encode())
    connectionSocket.send("Content-Type: text/html\r\n".encode())
    connectionSocket.send(f"Location: {location}\r\n".encode())

    connectionSocket.send('\r\n'.encode())
   

def error(ip, port):
    html = f"""<!DOCTYPE html>
<html>
<head><title>Error 404</title></head>
<body>
  <h1 style="color:red;">The file is not found</h1>
  <p><b>Yasmeen Amjad- 1230100</b></p>
  <p><b>Aya Jararaa - 1230069</b></p>
  <p><b>Reem Terawi - 1232207</b></p>
  <p>Client IP: {ip}</p>
  <p>Client Port: {port}</p>
</body>
</html>"""

    body = html.encode("utf-8")

    try:
        connectionSocket.sendall(
            ("HTTP/1.1 404 Not Found\r\n"
             "Content-Type: text/html\r\n"
             f"Content-Length: {len(body)}\r\n"
             "Connection: close\r\n"
             "\r\n").encode("utf-8") + body
        )
    except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError, OSError):
        
        pass


def parse_cookies(cookie_header: str):
    cookies = {}
    if not cookie_header:
        return cookies
    parts = cookie_header.split(";")
    for part in parts:
        if "=" in part:
            k, v = part.split("=", 1)
            cookies[k.strip()] = v.strip()
    return cookies

def save_user(username: str, password: str):
    # hash password using sha256 and store in data.txt
    hashed = hashlib.sha256(password.encode()).hexdigest()
    with open("data.txt", "a", encoding="utf-8") as f:
        f.write(f"{username}:{hashed}\n")

    print("data.txt path:", os.path.abspath("data.txt"))

def verify_login(username, password):
    # If data.txt does not exist, there are no registered users
    if not os.path.exists("data.txt"):
        return False

    # Hash the password entered by the user now
    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    # Open the users file and check line by line
    with open("data.txt", "r") as f:
        for line in f:
            # Each line looks like: username:hashed_password
            user, saved_hash = line.strip().split(":")

            # If the username matches compare the hashes
            if user == username:
                return saved_hash == hashed_password
    
    # If username was not found in the file
    return False

while True:

    connectionSocket, addr = serverSocket.accept()
    ip = addr[0]
    port = addr[1]
    print('Got connection from', "IP: " + ip + ", Port: " + str(port))

    # Receiving the HTTP request
    request = connectionSocket.recv(4096).decode()
    if not request:
        connectionSocket.close()
        continue

    print(request)

    try:
        header_part, body_text = request.split("\r\n\r\n", 1)
    except ValueError:
        header_part = request
        body_text = ""

    lines = header_part.split("\r\n")
    first_line = lines[0]
    print("First line:", first_line)

    try:
        method, path, version = first_line.split(" ")
        path = path.split("?", 1)[0]

        print("The path is : "+path)
        print("The version is:"+version)
    except ValueError:
        # Invalid request format, close connection
        connectionSocket.close()
        continue
    headers = {}
    for line in lines[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            headers[k.strip()] = v.strip()

   
    filename = None
    # Map paths to main_en.html
    if path in ["/", "/index.html", "/main_en.html", "/en"]:
        filename = "main_en.html"
        content_type = "text/html"

    elif path == "/ar":
        filename= "main_ar.html"
        content_type = "text/html"

    elif path.endswith(".html"):

      filename = path.lstrip("/")          # remove  "/"
      content_type = "text/html"

    # any .css file send that css with text/css
    elif path.endswith(".css"):
       filename = path.lstrip("/")
       content_type = "text/css"

    # any .png file  send that image with image/png
    elif path.endswith(".png"):
        filename = path.lstrip("/")
        content_type = "image/png"

    # any .jpg or .jpeg file send that image with image/jpeg
    elif path.endswith(".jpg") or path.endswith(".jpeg"):
        filename = path.lstrip("/")
        content_type = "image/jpeg"

    elif path =="/chat":
          Redirect_307("https://chatgpt.com/")
        
          continue

    elif path == "/cf":
        Redirect_307("https://www.cloudflare.com/")
        continue

    elif path == "/rt":
        Redirect_307("https://ritaj.birzeit.edu/")
        continue
############################################################################
    if path == "/register" and method.upper() == "POST":
        
        params = urllib.parse.parse_qs(body_text)
        username = params.get("username", [""])[0]
        password = params.get("password", [""])[0]

        if not username or not password:
            msg = "<h1>Missing username or password</h1>"
            body = msg.encode()
            connectionSocket.send("HTTP/1.1 400 Bad Request\r\n".encode())
            connectionSocket.send("Content-Type: text/html\r\n".encode())
            connectionSocket.send(f"Content-Length: {len(body)}\r\n".encode())
            connectionSocket.send("Connection: close\r\n".encode())
            connectionSocket.send("\r\n".encode())
            connectionSocket.sendall(body)
            connectionSocket.close()
            continue

        # save user in data.txt
        save_user(username, password)

        body = b"<h1>Registration successful! Please go to login.</h1>"
        connectionSocket.send("HTTP/1.1 200 OK\r\n".encode())
        connectionSocket.send("Content-Type: text/html\r\n".encode())
        connectionSocket.send(f"Content-Length: {len(body)}\r\n".encode())
        connectionSocket.send("Connection: close\r\n".encode())
        connectionSocket.send("\r\n".encode())
        connectionSocket.sendall(body)
        connectionSocket.close()
        continue
#############################################################################################
#############################################################################################
    if path in ["/login", "/login.html"] and method.upper() == "POST":

        params = urllib.parse.parse_qs(body_text)
        username = params.get("username", [""])[0]
        password = params.get("password", [""])[0]

        if not username or not password:
            
            connectionSocket.send(
               "HTTP/1.1 303 See Other\r\n"
                 "Location: /login.html?error=1\r\n"
                 "Connection: close\r\n"
                 "\r\n"
            .encode())
            connectionSocket.close()
            continue

        if not verify_login(username, password):
            connectionSocket.send(
                "HTTP/1.1 303 See Other\r\n"
                 "Location: /login.html?error=1\r\n"
                 "Connection: close\r\n"
                 "\r\n"
            .encode())
            connectionSocket.close()
            continue

        session_id = secrets.token_hex(16)
        sessions[session_id] = username

        if os.path.exists("protected.html"):
            with open("protected.html", "rb") as f:
                body = f.read()
        else:
            body = f"<h1>Logged in as {username} successfully!!</h1>".encode()

        connectionSocket.send("HTTP/1.1 200 OK\r\n".encode())
        connectionSocket.send("Content-Type: text/html\r\n".encode())
        connectionSocket.send(f"Content-Length: {len(body)}\r\n".encode())
        connectionSocket.send(f"Set-Cookie: session_id={session_id}\r\n".encode())
        connectionSocket.send("Connection: close\r\n".encode())
        connectionSocket.send("\r\n".encode())
        connectionSocket.sendall(body)
        connectionSocket.close()
        continue
#############################################################################################

    ###############################################################
        ###############################################################
    if path == "/protected.html":
        cookie_header = headers.get("Cookie", "")
        cookies = parse_cookies(cookie_header)
        session_id = cookies.get("session_id")

        if not session_id or session_id not in sessions:
            # Not logged in  redirect to login page
            if os.path.exists("login.html"):
                with open("login.html", "rb") as f:
                    body = f.read()
            else:
                body = b"<h1>Please login first</h1>"

            connectionSocket.send("HTTP/1.1 200 OK\r\n".encode())
            connectionSocket.send("Content-Type: text/html\r\n".encode())
            connectionSocket.send(f"Content-Length: {len(body)}\r\n".encode())
            connectionSocket.send("Connection: close\r\n".encode())
            connectionSocket.send("\r\n".encode())
            connectionSocket.sendall(body)
            connectionSocket.close()
            continue

        # If session is valid  show protected page
        if os.path.exists("protected.html"):
            with open("protected.html", "rb") as f:
                body = f.read()
        else:
            username = sessions.get(session_id, "User")
            body = f"<h1>Welcome {username}, your session is valid.</h1>".encode()

        connectionSocket.send("HTTP/1.1 200 OK\r\n".encode())
        connectionSocket.send("Content-Type: text/html\r\n".encode())
        connectionSocket.send(f"Content-Length: {len(body)}\r\n".encode())
        connectionSocket.send("Connection: close\r\n".encode())
        connectionSocket.send("\r\n".encode())
        connectionSocket.sendall(body)
        connectionSocket.close()
        continue

###################################################################################################

# ================= LOGOUT =================
    if path == "/logout":
        cookie_header = headers.get("Cookie", "")
        cookies = parse_cookies(cookie_header)
        session_id = cookies.get("session_id")

        # remove session from server side
        if session_id and session_id in sessions:
            del sessions[session_id]

        # after logout  go to login page (if exists)
        if os.path.exists("login.html"):
            with open("login.html", "rb") as f:
                body = f.read()
        else:
            body = b"<h1>You are logged out</h1>"

        connectionSocket.send("HTTP/1.1 200 OK\r\n".encode())
        connectionSocket.send("Content-Type: text/html\r\n".encode())
        connectionSocket.send(f"Content-Length: {len(body)}\r\n".encode())
        connectionSocket.send("Connection: close\r\n".encode())
        connectionSocket.send("\r\n".encode())
        connectionSocket.sendall(body)
        connectionSocket.close()
        continue

    # If we have a valid file and it exists, send it
    if filename and os.path.exists(filename):
        with open(filename, "rb") as f:
            body = f.read()

        connectionSocket.send("HTTP/1.1 200 OK\r\n".encode())
        connectionSocket.send(f"Content-Type: {content_type}\r\n".encode())
        connectionSocket.send(f"Content-Length: {len(body)}\r\n".encode())
        connectionSocket.send("Connection: close\r\n".encode())
        connectionSocket.send("\r\n".encode())
        connectionSocket.sendall(body)
    else:
        error(ip,port)
       


    
    connectionSocket.close()
