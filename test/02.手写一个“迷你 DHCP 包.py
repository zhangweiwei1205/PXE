from dataclasses import dataclass
import struct

@dataclass
class DHCPPacket:
    op: int
    xid: int

    def to_bytes(self):
        return struct.pack("!BI", self.op, self.xid)

    @classmethod
    def from_bytes(cls, data):
        op, xid = struct.unpack("!BI", data)
        return cls(op, xid)




p = DHCPPacket(1, 12345)

raw = p.to_bytes()

print(raw)

p2 = DHCPPacket.from_bytes(raw)

print(p2)