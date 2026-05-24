import struct

import socket


class DHCPPacket:

    def __init__(self):

        self.op = 0

        self.htype = 1

        self.hlen = 6

        self.hops = 0

        self.xid = 0

        self.secs = 0

        self.flags = 0

        self.ciaddr = "0.0.0.0"

        self.yiaddr = "0.0.0.0"

        self.siaddr = "0.0.0.0"

        self.giaddr = "0.0.0.0"

        self.chaddr = b""

        self.options = []


    DHCP_HEADER_FORMAT = (
        "!BBBB"
        "I"
        "HH"
        "4s"
        "4s"
        "4s"
        "4s"
        "16s"
        "64s"
        "128s"
    )

    @classmethod
    def from_bytes(cls, data):

        packet = cls()

        fields = struct.unpack(
            "!BBBBIHH4s4s4s4s16s64s128s4s",
            data[:240]
        )

        packet.op = fields[0]
        packet.htype = fields[1]
        packet.hlen = fields[2]
        packet.hops = fields[3]
        packet.xid = fields[4]
        packet.secs = fields[5]
        packet.flags = fields[6]
        packet.ciaddr = socket.inet_ntoa(fields[7])
        packet.yiaddr = socket.inet_ntoa(fields[8])
        packet.siaddr = socket.inet_ntoa(fields[9])
        packet.giaddr = socket.inet_ntoa(fields[10])
        packet.chaddr = fields[11][:packet.hlen]

        return packet




