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
    headers={
            'Server':'CrudeServer',
            'Content-Type': 'text/html',
        }
    status_codes = {
            200:'OK',
            404:'Not Found'
        }
    
    def handle_request(self, data: bytes) -> bytes:
        
        response_line = self.response_line(status_code=200)
        response_headers = self.response_headers()
        
        blank_line = b"\r\n"
        body = "Request received!\n"
        response_htmlbody=b"""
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


        # return (headers + response_htmlbody).encode('utf-8')
        return b"".join([response_line,response_headers,blank_line,response_htmlbody])

    def response_line(self,status_code):
        """Returns response line"""
        reason = self.status_codes[status_code]
        line = f"HTTP/1.1 {status_code} {reason}\r\n"
        return line.encode('utf-8')
        
    def response_headers(self, extra_headers=None):
        """Returns headers , extra_headers can be used to pass extra headers for the current response"""
        headers_copy = self.headers.copy()
        if extra_headers:
            headers_copy.update(extra_headers)
        headers = ""

        for h in headers_copy:
            headers += f"{h}: {headers_copy[h]}\r\n"
        return headers.encode('utf-8')

#Example of a HTTP request
# GET /index.html HTTP/1.1
# Host: example.com
# Connection: keep-alive
# User-Agent: Mozilla/5.0

#parsing incoming requests
class HTTPRequest:
    def __init__(self,data):
        self.method = None
        self.uri = None
        self.http_version="1.1"

        self.parse(data)

    def parse(self,data):
        lines = data.split(b"\r\n")
        request_line = lines[0]
        words = request_line.split(b" ")
        self.method = words[0].decode()
        if len(words) >1:
            self.uri = words[1].decode()
        
        if len(words) > 2:
            self.http_version = words[2]



if __name__ == "__main__":
    server = HTTPServer()
    # server = TCPServer()
    server.start()