from dataclasses import dataclass, field
import socket
import struct
import time


@dataclass
class DHCPPacket:

    op: int =1
    htype: int = 1
    hlen: int = 6
    hops: int = 0

    xid: int = 0

    secs: int = 3600
    flags: int = 0

    ciaddr: str = "0.0.0.0"
    yiaddr: str = "0.0.0.0"
    siaddr: str = "0.0.0.0"
    giaddr: str = "0.0.0.0"

    chaddr: bytes = b''

    options: dict = field(default_factory=dict)


    @classmethod
    def from_bytes(cls, data):

        fields = struct.unpack(
            "!BBBBIHH4s4s4s4s16s64s128s4s",
            data[:240]
        )

        packet = cls()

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

        options_data = data[240:]

        packet.options = parse_options(options_data)

        return packet

    def to_bytes(self):
        packet = struct.pack(
            "!BBBBIHH4s4s4s4s16s64s128s",
            self.op,
            self.htype,
            self.hlen,
            self.hops,
            self.xid,
            self.secs,
            self.flags,
            socket.inet_aton(self.ciaddr),
            socket.inet_aton(self.yiaddr),
            socket.inet_aton(self.siaddr),
            socket.inet_aton(self.giaddr),
            self.chaddr.ljust(16, b'\x00'),
            b'\x00' * 64,
            b'\x00' * 128
        )

        packet += b'\x63\x82\x53\x63'

        packet += build_options(self.options)

        return packet


def parse_options(data):

    options = {}

    pos = 0

    while pos < len(data):

        code = data[pos]

        if code == 255:
            break

        if code == 0:
            pos += 1
            continue

        length = data[pos + 1]

        value = data[pos+2:pos+2+length]

        options[code] = value

        pos += 2 + length

    return options





def build_options(options):

    result = b''

    for code, value in options.items():

        result += struct.pack(
            "!BB",
            code,
            len(value)
        )

        result += value

    result += b'\xff'

    return result


@dataclass
class Lease:

    ip: str

    mac: str

    expire: int

LEASE_DB = {}


IP_POOL = [
    "192.168.1.100",
    "192.168.1.101",
    "192.168.1.102",
]

def allocate_ip(mac):

    # 已有租约
    if mac in LEASE_DB:

        lease = LEASE_DB[mac]

        if lease.expire > time.time():
            return lease.ip

    # 分配新IP
    used_ips = {
        lease.ip
        for lease in LEASE_DB.values()
    }

    for ip in IP_POOL:

        if ip not in used_ips:

            LEASE_DB[mac] = Lease(
                ip=ip,
                mac=mac,
                expire=time.time() + 3600
            )

            return ip

    return None


DHCP_DISCOVER = 1
DHCP_OFFER = 2
DHCP_REQUEST = 3
DHCP_ACK = 5


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# 允许广播
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

# 绑定 DHCP 服务端端口
sock.bind(("192.168.1.1", 67))

print("DHCP Server started...")

while True:

    data, addr = sock.recvfrom(4096)

    packet = DHCPPacket.from_bytes(data)

    mac = ":".join(
        f"{b:02x}"
        for b in packet.chaddr
    )

    msg_type = packet.options[53][0]

    print(f"\n收到 {msg_type} from {mac}")

    if msg_type == DHCP_DISCOVER:

        ip = allocate_ip(mac)

        if not ip:
            continue

        offer = DHCPPacket()

        offer.op = 2

        offer.xid = packet.xid

        offer.yiaddr = ip

        offer.siaddr = "192.168.1.1"

        offer.chaddr = packet.chaddr

        offer.options[53] = b'\x02'

        offer.options[54] = socket.inet_aton("192.168.1.1")

        offer.options[1] = socket.inet_aton("255.255.255.0")

        print(offer)

        raw = offer.to_bytes()

        sock.sendto(
            raw,
            ("192.168.1.255", 68)
        )

        print(f"OFFER -> {ip}")

    elif msg_type == DHCP_REQUEST:

        ip = allocate_ip(mac)

        ack = DHCPPacket()

        ack.op = 2

        ack.xid = packet.xid

        ack.yiaddr = ip

        ack.siaddr = "192.168.1.1"

        ack.chaddr = packet.chaddr

        ack.options[53] = b'\x05'

        ack.options[54] = socket.inet_aton("192.168.1.1")

        ack.options[1] = socket.inet_aton("255.255.255.0")

        raw = ack.to_bytes()

        sock.sendto(
            raw,
            ("255.255.255.255", 68)
        )

        print(f"ACK -> {ip}")