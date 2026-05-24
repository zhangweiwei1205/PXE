# 第一步：构造 DHCP Header

import struct
import socket


def build_dhcp_offer(xid, client_mac):

    packet = b''

    # BOOTREPLY
    op = 2

    htype = 1
    hlen = 6
    hops = 0

    secs = 0
    flags = 0

    ciaddr = b'\x00\x00\x00\x00'

    # 给客户端的IP
    yiaddr = socket.inet_aton("192.168.1.100")

    siaddr = socket.inet_aton("192.168.1.1")

    giaddr = b'\x00\x00\x00\x00'

    # client hardware address
    chaddr = client_mac + b'\x00' * 10

    # server name
    sname = b'\x00' * 64

    # boot file
    file = b'\x00' * 128

    # magic cookie
    magic_cookie = b'\x63\x82\x53\x63'

    packet += struct.pack(
        "!BBBBIHH4s4s4s4s16s64s128s",
        op,
        htype,
        hlen,
        hops,
        xid,
        secs,
        flags,
        ciaddr,
        yiaddr,
        siaddr,
        giaddr,
        chaddr,
        sname,
        file
    )

    packet += magic_cookie

    return packet

def build_dhcp_options():

    options = b''

    # DHCP Message Type = OFFER
    options += struct.pack(
        "!BBB",
        53,  # option
        1,   # length
        2    # OFFER
    )

    # subnet mask
    options += b'\x01\x04\xff\xff\xff\x00'

    # router
    options += (
        b'\x03\x04' +
        socket.inet_aton("192.168.1.1")
    )

    # DNS
    options += (
        b'\x06\x04' +
        socket.inet_aton("8.8.8.8")
    )

    # DHCP Server Identifier
    options += (
        b'\x36\x04' +
        socket.inet_aton("192.168.1.1")
    )

    # lease time
    options += (
        b'\x33\x04' +
        struct.pack("!I", 3600)
    )

    # END
    options += b'\xff'

    return options