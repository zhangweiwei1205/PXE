import socket
import struct


sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# 允许广播
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

# 绑定 DHCP 服务端端口
sock.bind(("0.0.0.0", 67))

print("DHCP Server started...")


while True:
    data, addr = sock.recvfrom(4096)

    print(f"\n收到数据: {addr}")
    print(f"长度: {len(data)}")

    # DHCP 固定头解析
    op, htype, hlen, hops, xid = struct.unpack(
        "!BBBBI",
        data[:8]
    )

    print(f"op = {op}")
    print(f"xid = {xid}")

    # client mac 在 offset 28
    chaddr = data[28:28+16]

    mac = ":".join(f"{b:02x}" for b in chaddr[:hlen])

    print(f"MAC = {mac}")

    # DHCP options 从 240 开始
    options = data[240:]

    pos = 0

    while pos < len(options):

        code = options[pos]

        # END OPTION
        if code == 255:
            break

        # PAD OPTION
        if code == 0:
            pos += 1
            continue

        length = options[pos + 1]

        value = options[pos+2:pos+2+length]

        # DHCP Message Type
        if code == 53:
            msg_type = value[0]

            print(f"DHCP Message Type = {msg_type}")

        pos += 2 + length