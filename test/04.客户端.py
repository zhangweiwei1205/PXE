import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

sock.sendto(b"test", ("127.0.0.1", 6767))

data, _ = sock.recvfrom(4096)

print(data)