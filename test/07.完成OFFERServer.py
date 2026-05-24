import socket
import struct


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

sock.bind(("0.0.0.0", 67))


def build_offer(xid, client_mac):

    packet = b''

    packet += struct.pack(
        "!BBBBIHH4s4s4s4s16s64s128s",
        2,              # op
        1,              # htype
        6,              # hlen
        0,              # hops
        xid,
        0,
        0,
        b'\x00'*4,
        socket.inet_aton("192.168.1.100"),
        socket.inet_aton("192.168.1.1"),
        b'\x00'*4,
        client_mac + b'\x00'*10,
        b'\x00'*64,
        b'\x00'*128
    )

    packet += b'\x63\x82\x53\x63'

    options = b''

    options += b'\x35\x01\x02'

    options += (
        b'\x01\x04' +
        socket.inet_aton("255.255.255.0")
    )

    options += (
        b'\x03\x04' +
        socket.inet_aton("192.168.1.1")
    )

    options += (
        b'\x36\x04' +
        socket.inet_aton("192.168.1.1")
    )

    options += b'\xff'

    packet += options

    return packet


while True:

    data, addr = sock.recvfrom(4096)

    xid = struct.unpack("!I", data[4:8])[0]

    hlen = data[2]

    client_mac = data[28:28+hlen]

    print("收到DISCOVER")
    print(client_mac.hex(":"))

    offer = build_offer(xid, client_mac)

    sock.sendto(
        offer,
        ("255.255.255.255", 68)
    )

    print("已发送OFFER")