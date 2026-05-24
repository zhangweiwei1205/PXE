import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

sock.bind(("0.0.0.0", 6767))

while True:
    data, addr = sock.recvfrom(4096)

    print("收到:", addr, data)

    sock.sendto(b"hello", addr)