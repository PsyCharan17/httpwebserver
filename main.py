import socket

class TCPServer:
    def __init__(self, host='127.0.0.1', port=8888):
        self.host = host
        self.port = port

    def start(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((self.host, self.port))
        s.listen(5)
        print("Listening at", s.getsockname())

        while True:
            conn, addr = s.accept()
            print("Connected by", addr)

            # Read all data
            data_chunks = []
            conn.settimeout(1)
            try:
                while True:
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data_chunks.append(chunk)
            except socket.timeout:
                pass
            print('length of chunk array: ', len(data_chunks))
            request_data = b''.join(data_chunks)
            print("=== HTTP Request ===")
            print(request_data.decode('utf-8', errors='replace'))
            print("====================")

            # Get the response from the subclass
            response = self.handle_request(request_data)

            # Ensure it's bytes before sending
            if isinstance(response, str):
                response = response.encode('utf-8')

            conn.sendall(response)
            conn.close()

    def handle_request(self, data: bytes) -> bytes:
        """Handles incoming data and returns a response as bytes."""
        return data  # default: echo raw bytes


class HTTPServer(TCPServer):
    def handle_request(self, data: bytes) -> bytes:
        body = "Request received!\n"
        response_htmlbody="""
        <html>
            <body>
            <h1>Request received!</h1>
            <body>
            </html>
        """
        headers = (
            "HTTP/1.1 200 OK\r\n"
            "Server: Crude Server\r\n"
            "Content-Type: text/html\r\n"
            f"Content-Length: {len(response_htmlbody)}\r\n"
            "Connection: close\r\n"
            "\r\n"
        )


        return (headers + response_htmlbody).encode('utf-8')


if __name__ == "__main__":
    server = HTTPServer()
    server.start()
