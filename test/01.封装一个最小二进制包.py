import struct

packet = struct.pack(
    "!BBI",
    1,      # type
    10,     # length
    12345   # id
)

print(packet)


type_, length, id_ = struct.unpack("!BBI", packet)

print(type_)
print(length)
print(id_)