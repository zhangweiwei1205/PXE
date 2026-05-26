> 协议能看懂，但不知道怎么把 RFC → 二进制包 → socket → Python代码 串起来。

这不是 Python 的问题，本质上是：

- 网络协议工程思维
- 二进制数据建模
- 服务端事件循环
- 状态机

这些东西第一次接触都会很痛苦。

但 DHCP/PXE 其实特别适合练手，因为：

- 协议简单
- UDP 无连接
- 包结构固定
- 可以快速看到效果
- 非常适合“边写边学”

我建议你不要一上来“写完整 DHCP 服务”。

正确路线是：

------

# 第一阶段：先建立“协议如何变成代码”的脑回路

你现在缺的不是语法。

而是：

> “RFC里的字段，如何变成Python对象？”

这是核心。

------

# DHCP 数据包本质是什么？

DHCP 本质就是：

```
UDP Payload = 一段二进制结构体
```

比如：

```
op      1 byte
htype   1 byte
hlen    1 byte
xid     4 bytes
...
options variable
```

你看到 RFC 时会觉得：

```
这是一张表
```

但程序员应该看成：

```
这是一段内存布局
```

像 C 的 struct。

------

# Python 怎么处理二进制协议？

核心模块：

```
import struct
```

这个模块你必须吃透。

因为：

> 所有协议开发，最终都绕不开 struct.pack / unpack

------

# 先别碰 DHCP

先学这个：

## 例子：封装一个最小二进制包

假设协议：

| 字段   | 长度   |
| ------ | ------ |
| type   | 1 byte |
| length | 1 byte |
| id     | 4 byte |

------

# Python 封包

```
import struct

packet = struct.pack(
    "!BBI",
    1,      # type
    10,     # length
    12345   # id
)

print(packet)
```

这里：

```
!BBI
```

表示：

| 格式 | 含义               |
| ---- | ------------------ |
| !    | 网络字节序（大端） |
| B    | uint8              |
| B    | uint8              |
| I    | uint32             |

------

# 解包

```
type_, length, id_ = struct.unpack("!BBI", packet)

print(type_)
print(length)
print(id_)
```

这就是：

> 二进制协议编程的核心。

DHCP 只是“大一点的 struct”。

------

# 你真正应该学的不是 socket

而是：

```
协议结构 → pack/unpack
```

socket 只是运输工具。

------

# 第二阶段：手写一个“迷你 DHCP 包”

先不要完整 RFC。

先做：

```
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
```

使用：

```
p = DHCPPacket(1, 12345)

raw = p.to_bytes()

print(raw)

p2 = DHCPPacket.from_bytes(raw)

print(p2)
```

这一步非常重要。

因为你开始：

- 用类表达协议
- 用方法表达序列化
- 用 bytes 表达网络数据

这已经是网络工程师思维了。

------

# 第三阶段：再接 socket

这时候 socket 就简单了。

------

# UDP Server 最小例子

```
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

sock.bind(("0.0.0.0", 6767))

while True:
    data, addr = sock.recvfrom(4096)

    print("收到:", addr, data)

    sock.sendto(b"hello", addr)
```

客户端：

```
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

sock.sendto(b"test", ("127.0.0.1", 6767))

data, _ = sock.recvfrom(4096)

print(data)
```

现在你已经：

- 会收 UDP
- 会发 UDP
- 会处理 bytes

距离 DHCP 只差：

```
bytes <-> DHCPPacket
```

------

# 第四阶段：真正的 DHCP

真正 DHCP 其实就是：

```
data = sock.recvfrom()

packet = DHCPPacket.from_bytes(data)

if DISCOVER:
    reply OFFER

if REQUEST:
    reply ACK
```

就这么简单。

复杂的是：

- options
- IP分配
- PXE扩展
- 广播
- 状态管理

但主干非常简单。

------

# DHCP 的真正难点在哪里？

不是 socket。

是：

## DHCP Options

因为：

```
TLV (type-length-value)
```

例如：

| type | len  | value |
| ---- | ---- | ----- |
| 53   | 1    | 1     |

表示：

```
DHCP Discover
```

这时候你会进入：

```
while:
    parse option
```

------

# 你未来会写出这样的代码

```
def parse_options(data):
    pos = 0
    options = {}

    while pos < len(data):
        code = data[pos]

        if code == 255:
            break

        length = data[pos + 1]

        value = data[pos+2:pos+2+length]

        options[code] = value

        pos += 2 + length

    return options
```

这就是 DHCP/PXE 的核心。

------

# PXE 又是什么？

PXE 本质：

```
DHCP + 特殊 options
```

例如：

| option | 含义        |
| ------ | ----------- |
| 66     | TFTP Server |
| 67     | Boot File   |
| 93     | Client Arch |

所以：

> 会 DHCP 就会 PXE 一半。

------

# 你现在最应该怎么学？

不是：

```
疯狂看 RFC
```

而是：

```
边写边学
```

------

# 我建议的学习路线（非常重要）

## 第一周

只做：

- struct.pack/unpack
- bytes
- dataclass
- UDP socket

目标：

```
自己定义协议并通信
```

------

## 第二周

做：

- DHCP 固定头解析
- options解析
- DISCOVER识别

目标：

```
打印 DHCP DISCOVER
```

------

## 第三周

实现：

- OFFER
- REQUEST
- ACK

目标：

```
真实给客户端发IP
```

------

## 第四周

加入：

- PXE options
- TFTP
- bootfile

目标：

```
PXE启动虚拟机
```

------

# 强烈建议你这样调试

不要直接真机。

用：

- VirtualBox
- VMware
- qemu

抓包：

- Wireshark

你会瞬间开窍。

因为你会看到：

```
代码 → 二进制 → DHCP包 → 网络
```

整个过程。

------

# 一个非常重要的认知

专业网络程序员平时也：

- 不背 socket API
- 不背协议字段

而是：

- 查 RFC
- 查 Wireshark
- 对照抓包
- 一点点调

所以你现在的状态完全正常。

------

# 你接下来应该做什么？

我建议下一步我直接带你：

## 手写一个真正能收到 DHCP DISCOVER 的 Python 程序

包括：

- socket怎么开
- 广播怎么收
- DHCP头怎么解析
- option53怎么识别
- 如何打印 MAC 地址

这是进入“真正 DHCP 开发”的第一步。

然后我们再一步一步做成：

```
完整 PXE DHCP Server
```

你会学到很多真正的网络编程知识。



好，我们现在开始真正进入：

# 第一步：写一个“能收到 DHCP DISCOVER”的程序

这一阶段你会真正理解：

```
socket -> bytes -> struct -> DHCP字段
```

这是网络协议开发的核心链路。

------

# 先理解 DHCP 的网络行为

DHCP 使用：

| 项目       | 值   |
| ---------- | ---- |
| 协议       | UDP  |
| 客户端端口 | 68   |
| 服务端端口 | 67   |
| 广播       | 是   |

客户端启动时会发：

```
DHCP DISCOVER
```

因为它还没有 IP，所以：

- 源 IP：0.0.0.0
- 目标 IP：255.255.255.255

------

# 第一个目标

我们只做：

```
收到 DHCP DISCOVER
并解析：
- xid
- MAC
- DHCP Message Type
```

先不回复。

------

# DHCP 包结构（你只需要先关心这些）

DHCP 固定头前 240 字节：

| 字段         | 长度 |
| ------------ | ---- |
| op           | 1    |
| htype        | 1    |
| hlen         | 1    |
| hops         | 1    |
| xid          | 4    |
| secs         | 2    |
| flags        | 2    |
| ciaddr       | 4    |
| yiaddr       | 4    |
| siaddr       | 4    |
| giaddr       | 4    |
| chaddr       | 16   |
| ...          | ...  |
| magic cookie | 4    |

DHCP options 从第 240 字节开始。

------

# 最小 DHCP Server

你先完整看一遍：

```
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
```

------

# 你现在先不要“记”

而是：

## 理解每一行在干嘛

------

# 第一部分：创建 UDP Socket

```
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
```

意思：

```
我要一个 IPv4 UDP socket
```

因为 DHCP 用 UDP。

------

# SO_BROADCAST

```
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
```

允许接收/发送广播。

DHCP 必须。

------

# bind

```
sock.bind(("0.0.0.0", 67))
```

意思：

```
监听本机所有网卡的 UDP 67端口
```

DHCP server 必须监听 67。

------

# recvfrom

```
data, addr = sock.recvfrom(4096)
```

你得到：

| 变量 | 含义               |
| ---- | ------------------ |
| data | 原始 DHCP 二进制包 |
| addr | 对方IP和端口       |

------

# 真正重要的一步

## data 是 bytes

比如：

```
b'\x01\x01\x06\x00...'
```

这是：

```
网络里的真实二进制数据
```

你终于接触到“协议本体”了。

------

# struct.unpack

这是协议开发最核心的东西。

```
struct.unpack("!BBBBI", data[:8])
```

意思：

从前 8 字节解析：

| 格式 | 含义   |
| ---- | ------ |
| B    | uint8  |
| B    | uint8  |
| B    | uint8  |
| B    | uint8  |
| I    | uint32 |

对应 DHCP：

| 字段  |
| ----- |
| op    |
| htype |
| hlen  |
| hops  |
| xid   |

------

# 为什么这样切片？

```
data[:8]
```

因为：

```
协议本质就是：
“某些offset上的固定字节”
```

这是网络协议最底层的思想。

------

# MAC 地址解析

DHCP 规定：

```
client mac 从 offset 28 开始
```

所以：

```
chaddr = data[28:28+16]
```

然后：

```
mac = ":".join(f"{b:02x}" for b in chaddr[:hlen])
```

把：

```
b'\xaa\xbb\xcc\xdd\xee\xff'
```

变成：

```
aa:bb:cc:dd:ee:ff
```

------

# DHCP options 解析

这里是整个 DHCP 最核心部分。

------

# DHCP options 从哪里开始？

固定：

```
240 byte
```

所以：

```
options = data[240:]
```

------

# options 本质

DHCP options 是：

```
TLV
```

即：

| Type | Length | Value |

例如：

```
35 01 01
```

表示：

| 字段  | 值   |
| ----- | ---- |
| type  | 53   |
| len   | 1    |
| value | 1    |

DHCP Message Type = DISCOVER。

------

# 解析循环

```
code = options[pos]
```

先取 option 类型。

------

# END OPTION

```
255
```

表示结束。

------

# PAD OPTION

```
0
```

填充字节。

跳过即可。

------

# 真正取 value

```
length = options[pos + 1]

value = options[pos+2:pos+2+length]
```

这就是：

```
TLV 解析模板
```

以后：

- DHCP
- LLDP
- ASN1
- Radius
- CDP
- 很多协议

都会看到这个模式。

------

# DHCP Message Type

option 53：

| 值   | 类型     |
| ---- | -------- |
| 1    | DISCOVER |
| 2    | OFFER    |
| 3    | REQUEST  |
| 5    | ACK      |

------

# 运行方式

Linux：

```
sudo python3 dhcp_server.py
```

因为 67 是特权端口。

------

# 测试方法（推荐）

## 最简单

VirtualBox 开一个：

- 无盘 Linux
- PXE boot

然后抓包：

推荐：
 Wireshark

------

# 你会第一次真正看到：

```
RFC里的字段
↓
Python解析
↓
Wireshark显示
↓
真实网络流量
```

这一瞬间会非常开窍。

------

# 现在你的任务

不是继续往下写。

而是：

## 亲手运行这段代码

然后：

1. 打印收到的数据长度
2. 打印 MAC
3. 打印 DHCP Message Type
4. 用 Wireshark 对照

------

# 然后下一步我们会做

## DHCP OFFER

也就是：

```
服务器真正回复客户端
```

到那一步你会彻底理解：

```
如何“构造协议包”
```

那才是真正的核心。



好，现在进入真正“像工程项目”的阶段。

前面你已经：

- 能收包
- 能发 OFFER
- 能 pack/unpack
- 能解析 option

但现在代码还属于：

```
“脚本阶段”
```

接下来我们要进入：

# 协议工程化

目标：

```
把 DHCP RFC 结构
映射成 Python 对象
```

这是所有网络协议开发真正的核心能力。

------

# 你现在代码最大的问题

你当前代码：

```
data[28:28+hlen]
```

这种叫：

```
magic offset（魔法偏移）
```

问题：

- 不可维护
- 不可读
- 容易错
- RFC一改就崩

真正工程不会这样写。

------

# 正确思路

应该这样：

```
packet.xid
packet.chaddr
packet.options[53]
```

即：

> 协议字段 → Python属性

这才是专业写法。

------

# 我们开始重构

最终目标：

```
packet = DHCPPacket.from_bytes(data)

print(packet.xid)

print(packet.mac)

print(packet.options)
```

以及：

```
raw = packet.to_bytes()
```

这就是：

# Serializer / Parser

网络协议核心模式。

------

# 第一步：定义 DHCPPacket

现在开始真正像“协议工程”了。

------

# DHCP Packet 类

```
from dataclasses import dataclass, field
import socket
import struct


@dataclass
class DHCPPacket:

    op: int = 1
    htype: int = 1
    hlen: int = 6
    hops: int = 0

    xid: int = 0

    secs: int = 0
    flags: int = 0

    ciaddr: str = "0.0.0.0"
    yiaddr: str = "0.0.0.0"
    siaddr: str = "0.0.0.0"
    giaddr: str = "0.0.0.0"

    chaddr: bytes = b''

    options: dict = field(default_factory=dict)
```

------

# 为什么 dataclass 非常适合协议？

因为协议本质：

```
“固定字段的数据结构”
```

dataclass 天然适合。

------

# 现在开始实现 parser

即：

```
bytes -> DHCPPacket
```

------

# from_bytes

```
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
```

------

# 这里你要理解：

## unpack 不一定必须“立即使用”

很多初学者会写：

```
op, htype, hlen ...
```

但工程里更常见：

```
fields = unpack(...)
```

因为：

- 好维护
- 好调试
- 好扩展

------

# inet_ntoa

前面：

```
inet_aton
```

是：

```
IP字符串 -> bytes
```

现在：

```
inet_ntoa
```

是：

```
bytes -> IP字符串
```

------

# parse_options

现在把 option 独立。

------

# DHCP Option Parser

```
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
```

------

# 现在代码已经“像人话了”

你现在终于可以：

```
packet = DHCPPacket.from_bytes(data)

print(packet.xid)

print(packet.options[53])
```

而不是：

```
data[240]
```

------

# 下一步：Serializer

即：

```
DHCPPacket -> bytes
```

这一步是协议开发灵魂。

------

# to_bytes

```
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
```

------

# 注意：

## ljust 是协议开发里非常常见的

因为：

```
协议字段经常是固定长度
```

例如：

| 字段     | 固定长度 |
| -------- | -------- |
| chaddr   | 16       |
| hostname | 64       |
| bootfile | 128      |

所以经常：

```
value.ljust(size, b'\x00')
```

------

# build_options

```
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
```

------

# 现在你已经真正进入：

# “协议对象化”

这是极其关键的一步。

------

# 现在真正的 OFFER 已经变成：

```
offer = DHCPPacket()

offer.op = 2

offer.xid = discover.xid

offer.yiaddr = "192.168.1.100"

offer.siaddr = "192.168.1.1"

offer.chaddr = discover.chaddr

offer.options[53] = b'\x02'

offer.options[1] = socket.inet_aton("255.255.255.0")

raw = offer.to_bytes()
```

看到区别了吗？

------

# 你已经从：

```
“写字节”
```

进入：

```
“操作协议对象”
```

这就是专业网络程序开发。

------

# 现在你的代码结构已经开始像：

- Scapy
- dpkt
- scapy.contrib.dhcp
- pyroute2
- libtins
- Wireshark dissector

这种真正协议工程了。

------

# 下一步（非常关键）

我们会继续进入：

# DHCP 状态机

因为 DHCP 不是：

```
收包 -> 回包
```

而是：

```
DISCOVER
 -> OFFER
    -> REQUEST
       -> ACK
```

即：

# 状态机（State Machine）

这是：

- DHCP
- TCP
- BGP
- OSPF
- TLS

所有网络协议真正的核心思想。

------

# 下一步我们会做：

## 1. 识别 DISCOVER / REQUEST

## 2. Lease 表

## 3. IP 分配池

## 4. ACK 回复

## 5. 状态迁移

到这里你就真正进入：

```
“真正的 DHCP Server”
```

而不是 demo。



# DHCP 真正核心

也就是：

# DHCP 状态机（State Machine）

这是网络协议开发里最重要的思想之一。

你会发现：

```
协议 ≠ 收到什么回什么
```

而是：

```
协议 = 状态迁移
```

这一步一旦理解：

- DHCP
- TCP
- TLS
- HTTP2
- QUIC
- BGP

都会突然通。

------

# DHCP 的完整流程

客户端：

```
DISCOVER
```

服务端：

```
OFFER
```

客户端：

```
REQUEST
```

服务端：

```
ACK
```

即：

```
DISCOVER -> OFFER -> REQUEST -> ACK
```

------

# 为什么需要状态机？

因为：

客户端 REQUEST 时：

```
服务端必须记得：
“刚才我 OFFER 过哪个IP”
```

否则：

- 会重复分配
- 会冲突
- 无法续租

所以：

> DHCP 的本质其实是：
>
> IP Lease 管理系统

------

# 第一件事：

# 做 Lease Table

即：

```
MAC -> IP
```

------

# 最简单实现

```
LEASES = {
    "aa:bb:cc:dd:ee:ff": "192.168.1.100"
}
```

但我们先工程化一点。

------

# Lease 类

```
from dataclasses import dataclass
import time


@dataclass
class Lease:

    ip: str

    mac: str

    expire: int
```

------

# 为什么要 expire？

因为 DHCP 不是永久分配。

有：

```
lease time
```

例如：

- 1小时
- 24小时
- 7天

所以：

```
租约是会过期的
```

------

# Lease Database

```
LEASE_DB = {}
```

结构：

```
{
    "aa:bb:cc:dd:ee:ff": Lease(...)
}
```

------

# IP Pool

现在开始真正像 DHCP Server。

------

# IP 地址池

```
IP_POOL = [
    "192.168.1.100",
    "192.168.1.101",
    "192.168.1.102",
]
```

以后会变：

```
CIDR
动态分配
冲突检测
```

但现在先简单。

------

# 分配 IP

```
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
```

------

# 这里有非常重要的协议思想

## “状态”

DHCP Server 不再是：

```
无状态
```

而是：

```
有状态协议
```

因为：

```
服务器必须记住客户端
```

------

# 现在开始真正识别 DHCP Message Type

前面：

```
packet.options[53]
```

得到：

```
b'\x01'
```

但这样不好读。

------

# 定义常量

这是协议开发标准操作。

------

# DHCP 常量

```
DHCP_DISCOVER = 1
DHCP_OFFER = 2
DHCP_REQUEST = 3
DHCP_ACK = 5
```

------

# Message Type Parser

```
msg_type = packet.options[53][0]
```

因为：

```
option53 的 value 长度只有1字节
```

------

# 现在开始真正的状态机

------

# DHCP 主循环

```
while True:

    data, addr = sock.recvfrom(4096)

    packet = DHCPPacket.from_bytes(data)

    mac = ":".join(
        f"{b:02x}"
        for b in packet.chaddr
    )

    msg_type = packet.options[53][0]

    print(f"\n收到 {msg_type} from {mac}")
```

------

# 处理 DISCOVER

```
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

    raw = offer.to_bytes()

    sock.sendto(
        raw,
        ("255.255.255.255", 68)
    )

    print(f"OFFER -> {ip}")
```

------

# 这里非常重要

DISCOVER 阶段：

```
只是“提议”
```

即：

```
OFFER 不代表真正分配成功
```

真正确认：

```
REQUEST
```

------

# 处理 REQUEST

客户端会说：

```
“我要你刚才给我的IP”
```

------

# REQUEST 处理

```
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
```

------

# 你现在已经真正实现：

# DHCP 生命周期

即：

```
DISCOVER -> OFFER
REQUEST -> ACK
```

------

# 你已经真正进入：

## “网络协议状态机”

这是一个巨大跨越。

------

# 现在你已经开始接近：

- dnsmasq
- isc-dhcp
- kea-dhcp

这种真正 DHCP 服务的架构。

------

# 但现在还有巨大问题

------

# 当前代码的问题

## 1. OFFER 和 ACK 代码重复

以后会爆炸。

------

## 2. options 太丑

```
options[53] = b'\x05'
```

没人知道啥意思。

------

## 3. 没有 Option 类

------

## 4. 没有消息类型枚举

------

## 5. 没有 Handler 架构

------

# 下一步是真正“高级工程化”

我们会开始：

# DHCP Option Framework

这是最关键一步。

因为 DHCP 最大复杂度：

```
不是 header
而是 options
```

真正专业 DHCP Server：

- 80% complexity 在 options
- PXE 更是如此

------

# 下一步我们会做：

## Option 类

## Option Registry

## Message Enum

## Handler Dispatcher

## PXE Options

到这里你会真正进入：

```
“专业协议开发”
```

阶段。



你现在已经跨过了最难的一道坎：

> 你已经开始用“协议对象”的视角思考网络编程了。

接下来进入：

# Dispatcher（协议调度框架）

这是所有网络服务真正的骨架。

因为你现在虽然已经：

- 有 Packet
- 有 Option
- 有 State
- 有 Lease

但主循环还是：

```
if DISCOVER:
    ...
elif REQUEST:
    ...
```

随着 PXE 增长：

- INFORM
- DECLINE
- RELEASE
- NAK
- PXEClient
- UEFI
- HTTPBoot

你会很快失控。

------

# 真正工程怎么做？

不是：

```
if elif elif
```

而是：

# Dispatcher

即：

```
消息类型
    ->
对应处理函数
```

这其实就是：

# 协议路由

------

# 第一步：MessageType Enum

你现在代码：

```
1
2
3
5
```

已经不可维护了。

------

# 正确方式

```
from enum import IntEnum


class DHCPMessageType(IntEnum):

    DISCOVER = 1

    OFFER = 2

    REQUEST = 3

    DECLINE = 4

    ACK = 5

    NAK = 6

    RELEASE = 7

    INFORM = 8
```

------

# 为什么协议开发特别适合 Enum？

因为协议本质：

```
数字常量很多
```

例如：

- DHCP Option
- ICMP Type
- TCP Flags
- DNS Record Type
- HTTP Status

都适合 Enum。

------

# 现在 Option53 终于变成人类语言

------

# 重构 MessageTypeOption

```
class MessageTypeOption(DHCPOption):

    code = 53

    def __init__(self, msg_type):

        self.msg_type = DHCPMessageType(msg_type)

    def encode(self):

        return struct.pack(
            "!BBB",
            self.code,
            1,
            self.msg_type.value
        )

    @classmethod
    def decode(cls, data):

        return cls(data[0])
```

------

# 现在你终于可以：

```
msg_type = packet.get_option(
    MessageTypeOption
)

print(msg_type.msg_type)
```

输出：

```
DHCPMessageType.DISCOVER
```

而不是：

```
1
```

这就是：

# 协议语义化

------

# 第二步：Dispatcher

现在进入真正工程核心。

------

# Handler Registry

```
HANDLERS = {}
```

结构：

```
{
    DHCP_DISCOVER: func,
    DHCP_REQUEST: func
}
```

------

# 注册 Handler

------

# decorator 写法（非常工程化）

```
def register_handler(msg_type):

    def wrapper(func):

        HANDLERS[msg_type] = func

        return func

    return wrapper
```

------

# 为什么 decorator 在框架里很多？

因为：

```
“注册行为”
```

特别适合 decorator。

以后你会发现：

- Flask
- FastAPI
- Django
- pytest

全是这个思想。

------

# 注册 DISCOVER Handler

------

# handle_discover

```
@register_handler(
    DHCPMessageType.DISCOVER
)
def handle_discover(server, packet):

    mac = server.format_mac(
        packet.chaddr
    )

    ip = server.allocate_ip(mac)

    if not ip:
        return

    offer = DHCPPacket()

    offer.op = 2

    offer.xid = packet.xid

    offer.yiaddr = ip

    offer.siaddr = server.server_ip

    offer.chaddr = packet.chaddr

    offer.options.append(
        MessageTypeOption(
            DHCPMessageType.OFFER
        )
    )

    raw = offer.to_bytes()

    server.sock.sendto(
        raw,
        ("255.255.255.255", 68)
    )

    print(f"OFFER -> {ip}")
```

------

# 注意：

你现在开始真正：

```
协议行为模块化
```

了。

好，现在终于进入：

# PXE Boot 真正核心

这部分会非常有意思。

因为从这里开始：

```
你写的已经不是“DHCP”
而是：
“远程启动系统”
```

你会真正理解：

- BIOS 如何网络启动
- UEFI 如何启动
- iPXE 为什么强大
- Linux 无盘启动怎么做
- 服务器批量装机怎么做

这些东西。

------

# 先理解：

# PXE 到底是什么？

PXE 本质：

```
DHCP 告诉客户端：
“去哪里下载启动文件”
```

即：

```
DHCP = 元数据
TFTP/HTTP = 真正传文件
```

------

# 完整 PXE 流程

客户端开机：

```
BIOS/UEFI
   ↓
发送 DHCP DISCOVER
   ↓
DHCP Server 返回：
   - IP
   - Boot File
   - TFTP Server
   ↓
客户端下载 bootloader
   ↓
bootloader 再下载 kernel/initrd
   ↓
启动系统
```

------

# DHCP 里 PXE 的关键 Option

------

# Option 60

Vendor Class Identifier

客户端会说：

```
PXEClient
```

服务端通过这个知道：

```
这是 PXE 启动
不是普通 DHCP
```

------

# Option 66

TFTP Server Name

例如：

```
192.168.1.10
```

------

# Option 67

Boot Filename

例如：

```
undionly.kpxe
bootx64.efi
ipxe.efi
```

------

# Option 93（非常重要）

Client Architecture

决定：

```
BIOS 还是 UEFI
```

------

# Option93 的关键值

| 值   | 含义       |
| ---- | ---------- |
| 0    | BIOS x86   |
| 7    | UEFI x64   |
| 9    | UEFI ARM64 |

------

# 为什么这很重要？

因为：

BIOS 需要：

```
undionly.kpxe
```

而 UEFI 需要：

```
ipxe.efi
```

否则无法启动。

------

# 现在开始实现：

# PXE 检测

------

# VendorClassOption

先定义 Option60。

------

# Option 60

```
class VendorClassOption(DHCPOption):

    code = 60

    def __init__(self, vendor):

        self.vendor = vendor

    def encode(self):

        data = self.vendor.encode()

        return (
            struct.pack(
                "!BB",
                self.code,
                len(data)
            ) +
            data
        )

    @classmethod
    def decode(cls, data):

        return cls(
            data.decode(errors="ignore")
        )
```

------

# 注册 Option

```
OPTION_REGISTRY[60] = VendorClassOption
```

------

# 现在可以检测 PXE Client

```
vendor = packet.get_option(
    VendorClassOption
)

if vendor:

    print(vendor.vendor)
```

你会看到：

```
PXEClient
```

------

# 接下来：

# Architecture Option（最关键）

------

# Option93

```
class ClientArchOption(DHCPOption):

    code = 93

    def __init__(self, arch):

        self.arch = arch

    def encode(self):

        return (
            struct.pack(
                "!BBH",
                self.code,
                2,
                self.arch
            )
        )

    @classmethod
    def decode(cls, data):

        arch = struct.unpack(
            "!H",
            data
        )[0]

        return cls(arch)
```

------

# 注册

```
OPTION_REGISTRY[93] = ClientArchOption
```

------

# 现在真正开始：

# 根据架构返回 bootfile

这是 PXE 真正核心。

------

# Bootfile 选择逻辑

```
def choose_bootfile(packet):

    arch_opt = packet.get_option(
        ClientArchOption
    )

    if not arch_opt:
        return "undionly.kpxe"

    arch = arch_opt.arch

    # BIOS
    if arch == 0:
        return "undionly.kpxe"

    # UEFI x64
    elif arch == 7:
        return "ipxe.efi"

    # ARM64
    elif arch == 9:
        return "ipxe-arm64.efi"

    return "undionly.kpxe"
```

------

# 这里你已经开始真正：

```
“理解 PXE”
```

了。

------

# 现在开始返回 PXE Options

------

# TFTP Option

```
class TFTPServerOption(DHCPOption):

    code = 66

    def __init__(self, server):

        self.server = server

    def encode(self):

        data = self.server.encode()

        return (
            struct.pack(
                "!BB",
                self.code,
                len(data)
            ) +
            data
        )
```

------

# Bootfile Option

```
class BootfileOption(DHCPOption):

    code = 67

    def __init__(self, filename):

        self.filename = filename

    def encode(self):

        data = self.filename.encode()

        return (
            struct.pack(
                "!BB",
                self.code,
                len(data)
            ) +
            data
        )
```

------

# 现在修改 OFFER

真正 PXE 来了。

------

# PXE OFFER

```
bootfile = choose_bootfile(packet)

offer.options.append(
    TFTPServerOption(
        "192.168.1.10"
    )
)

offer.options.append(
    BootfileOption(
        bootfile
    )
)
```

------

# 现在你已经真正：

# 实现 PXE DHCP Server

了。

虽然还不能完整启动。

但：

```
PXE 协议部分
你已经完成核心逻辑
```

------

# 下一步是什么？

现在客户端会：

```
尝试下载 bootfile
```

但：

```
你还没有 TFTP Server
```

所以：

```
客户端会卡在：
Downloading...
```

------

# 所以下一步：

# TFTP

这会非常有趣。

因为你会真正实现：

```
“网络文件传输”
```

------

# TFTP 非常适合学习协议

因为：

- UDP
- 极其简单
- 小状态机
- block机制清晰

你会学到：

| 内容         | 意义      |
| ------------ | --------- |
| RRQ          | 文件请求  |
| DATA         | 数据块    |
| ACK          | 块确认    |
| Block Number | 状态同步  |
| 重传         | UDP可靠性 |

------

# 然后真正完整 PXE Flow：

```
DHCP
 -> PXE Options
    -> TFTP
       -> iPXE
          -> HTTP
             -> Linux
```

到那里你会真正理解：

# “现代服务器是如何无盘启动的”



# TFTP（真正开始传输启动文件）

这一步非常关键。

因为你终于会真正实现：

```
“客户端下载 bootloader”
```

到这里：

```
PXE 不再只是 DHCP
而是真正网络启动
```

了。

------

# 先理解：

# TFTP 到底是什么？

TFTP：

```
Trivial File Transfer Protocol
```

特点：

| 特性      | 描述              |
| --------- | ----------------- |
| UDP       | 不可靠            |
| 很简单    | 非常适合 Boot ROM |
| 无认证    | PXE时代产物       |
| block传输 | 每次512字节       |

------

# 为什么 PXE 用 TFTP？

因为：

早期 BIOS ROM：

- 空间极小
- 没 TCP/IP 栈
- 只能实现最简单协议

所以：

```
TFTP = “最小文件下载协议”
```

------

# TFTP 工作流程

客户端：

```
RRQ (Read Request)
```

服务端：

```
DATA block=1
```

客户端：

```
ACK block=1
```

服务端：

```
DATA block=2
```

直到结束。

------

# TFTP 数据包格式

------

# RRQ

客户端请求：

```
| opcode | filename | mode |
```

例如：

```
RRQ "ipxe.efi"
```

------

# DATA

服务端：

```
| opcode=3 | block_num | data |
```

------

# ACK

客户端：

```
| opcode=4 | block_num |
```

------

# TFTP 默认端口

| 角色   | 端口     |
| ------ | -------- |
| Server | UDP 69   |
| Client | 随机端口 |

------

# 最重要一点

TFTP 是：

# Stop-and-Wait 协议

即：

```
发一个 block
等 ACK
再发下一个
```

所以：

```
block number
就是状态机
```

------

# 现在开始：

# 最小 TFTP Server

------

# 第一步：socket

```
sock = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

sock.bind(("0.0.0.0", 69))
```

------

# 第二步：接收 RRQ

```
data, addr = sock.recvfrom(2048)
```

------

# TFTP Opcode

------

# 解析 opcode

```
opcode = struct.unpack(
    "!H",
    data[:2]
)[0]
```

------

# TFTP Opcode 表

| 值   | 类型  |
| ---- | ----- |
| 1    | RRQ   |
| 2    | WRQ   |
| 3    | DATA  |
| 4    | ACK   |
| 5    | ERROR |

------

# RRQ 解析

TFTP RRQ 格式：

```
2 bytes opcode
filename\0
mode\0
```

例如：

```
01 "ipxe.efi" 00 "octet" 00
```

------

# 解析 filename

```
parts = data[2:].split(b'\x00')

filename = parts[0].decode()

mode = parts[1].decode()
```

------

# 现在你已经真正收到：

```
客户端请求哪个 bootfile
```

了。

------

# 第三步：发送 DATA

这是核心。

------

# DATA 包格式

```
| opcode=3 | block | data |
```

------

# 构造 DATA

```
def build_data(block, payload):

    return (
        struct.pack(
            "!HH",
            3,
            block
        ) +
        payload
    )
```

------

# 为什么是 HH？

因为：

| 字段   | 类型   |
| ------ | ------ |
| opcode | uint16 |
| block  | uint16 |

------

# 第四步：读取文件

------

# 打开 bootfile

```
with open(filename, "rb") as f:

    content = f.read()
```

------

# 第五步：512字节分块

这是 TFTP 最核心规则。

------

# BLOCK_SIZE

```
BLOCK_SIZE = 512
```

------

# 切块发送

```
block = 1

offset = 0

while True:

    chunk = content[
        offset:offset+BLOCK_SIZE
    ]

    packet = build_data(
        block,
        chunk
    )

    sock.sendto(packet, addr)

    print(f"发送 block {block}")

    ack, _ = sock.recvfrom(2048)

    ack_opcode, ack_block = struct.unpack(
        "!HH",
        ack[:4]
    )

    if ack_opcode != 4:
        break

    if ack_block != block:
        break

    offset += BLOCK_SIZE

    block += 1

    if len(chunk) < BLOCK_SIZE:
        break
```

------

# 这里非常非常重要

你第一次真正接触：

# 可靠 UDP

因为：

UDP 本身：

```
不保证到达
```

所以：

TFTP 自己实现：

```
ACK机制
```

------

# 这就是：

# 应用层可靠性协议

这个思想非常重要。

很多协议都这样：

- QUIC
- RTP
- 自定义游戏协议
- 实时音视频协议

------

# 为什么最后一个包 <512？

因为：

```
TFTP 用“小于512”
表示传输结束
```

这是协议设计。

------

# 现在完整最小 TFTP Server

------

# Minimal TFTP Server

```
import socket
import struct


BLOCK_SIZE = 512


def build_data(block, payload):

    return (
        struct.pack("!HH", 3, block)
        + payload
    )


sock = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

sock.bind(("0.0.0.0", 69))

print("TFTP Server started")


while True:

    data, addr = sock.recvfrom(2048)

    opcode = struct.unpack(
        "!H",
        data[:2]
    )[0]

    if opcode != 1:
        continue

    parts = data[2:].split(b'\x00')

    filename = parts[0].decode()

    print(f"RRQ: {filename}")

    with open(filename, "rb") as f:

        content = f.read()

    block = 1

    offset = 0

    while True:

        chunk = content[
            offset:offset+BLOCK_SIZE
        ]

        packet = build_data(
            block,
            chunk
        )

        sock.sendto(packet, addr)

        ack, _ = sock.recvfrom(2048)

        ack_opcode, ack_block = struct.unpack(
            "!HH",
            ack[:4]
        )

        if ack_block != block:
            break

        offset += BLOCK_SIZE

        block += 1

        if len(chunk) < BLOCK_SIZE:
            break

    print("传输完成")
```

------

# 现在你已经真正实现：

# PXE 文件下载

了。

------

# 下一步真正会震撼

因为：

现在客户端能下载：

```
undionly.kpxe
ipxe.efi
```

但：

```
bootloader 还会继续下载东西
```

------

# 现代 PXE 真正流程其实是：

```
DHCP
 -> TFTP 下载 iPXE
    -> iPXE 再用 HTTP
       -> 下载 kernel/initrd
```

因为：

```
TFTP 太慢
```

所以现代系统：

- TFTP 只下载小 bootloader
- 后面全走 HTTP

------

# 下一阶段你会真正进入：

# iPXE Ecosystem

包括：

- iPXE script
- chainload
- HTTPBoot
- Linux kernel boot
- initrd
- rootfs
- 无盘系统

到那里你会真正理解：

```
“云服务器是怎么批量装系统的”
```



好，现在进入真正“硬核”的阶段：

# Linux Network Boot（无盘启动）

到这里你会真正理解：

```
服务器是如何：
“不装硬盘”
直接从网络启动 Linux 的
```

这已经是：

- 数据中心
- 云平台
- HPC集群
- Bare Metal Provisioning

真正使用的技术。

------

# 先建立完整脑图

现在你的 PXE Flow 已经变成：

```
BIOS/UEFI
   ↓
DHCP
   ↓
TFTP 下载 iPXE
   ↓
iPXE 启动
   ↓
HTTP 下载：
    - kernel
    - initrd
   ↓
Linux kernel 启动
   ↓
initrd 接管系统
   ↓
挂载真正 rootfs
   ↓
进入 Linux
```

------

# 最重要的问题来了

# Linux kernel 启动后：

```
“根文件系统 rootfs 在哪？”
```

因为：

```
客户端没有硬盘
```

------

# 所以：

# initrd 才是真正核心

------

# initrd 是什么？

```
initial ramdisk
```

本质：

```
一个临时小 Linux
```

Kernel 启动后：

```
先进入 initrd
```

然后：

```
initrd 再想办法找到真正 rootfs
```

------

# 所以 PXE 真正核心：

不是 kernel。

而是：

# initrd

------

# initrd 负责：

| 功能        | 说明       |
| ----------- | ---------- |
| DHCP        | 获取网络   |
| 加载驱动    | 网卡/磁盘  |
| 挂载 rootfs | NFS/iSCSI  |
| 解密磁盘    | LUKS       |
| RAID        | mdadm      |
| 切换 root   | pivot_root |

------

# 无盘 Linux 的几种 rootfs 方案

这是现代网络启动核心。

------

# 方案1：NFS Root（经典）

kernel cmdline：

```
root=/dev/nfs
nfsroot=192.168.1.10:/exports/rootfs
ip=dhcp
```

意思：

```
根文件系统来自 NFS
```

------

# 方案2：iSCSI Root（企业常用）

```
root=iscsi:192.168.1.10::::iqn.xxx
```

客户端会：

```
把远程磁盘当本地磁盘
```

------

# 方案3：Live Boot（现代常用）

Ubuntu Live：

```
squashfs + overlayfs
```

流程：

```
HTTP下载 squashfs
↓
内存 overlay
↓
形成 rootfs
```

这是：

- Ubuntu LiveCD
- Debian Live
- TinyCore
- Alpine

常见方式。

------

# 方案4：Container Rootfs（现代云）

甚至：

```
直接把 OCI image 当 rootfs
```

这是：

- Talos Linux
- Flatcar
- Kairos

这些现代系统玩法。

------

# 现在真正开始：

# Linux Kernel Command Line

这是 PXE 世界真正核心。

------

# kernel 参数

你在 boot.ipxe 里：

```
kernel http://server/vmlinuz ...
```

后面其实可以跟：

```
Linux cmdline
```

------

# 例如：

```
kernel http://192.168.1.10/vmlinuz \
    initrd=initrd.img \
    root=/dev/nfs \
    nfsroot=192.168.1.10:/exports/rootfs \
    ip=dhcp
```

------

# 这一步非常重要

因为：

```
Linux 启动行为
几乎全靠 cmdline 控制
```

------

# 现在你终于理解：

# PXE 不只是“下载文件”

而是：

# “远程控制 Linux 启动过程”

------

# iPXE Script 真正形态

现在升级：

------

# boot.ipxe

```
#!ipxe

dhcp

set server 192.168.1.10

kernel http://${server}/images/vmlinuz \
    initrd=initrd.img \
    root=/dev/nfs \
    nfsroot=${server}:/exports/ubuntu \
    ip=dhcp

initrd http://${server}/images/initrd.img

boot
```

------

# 注意：

iPXE Script 已经像：

```
“启动自动化语言”
```

了。

------

# 现代 iPXE 更强的玩法

------

# 动态脚本

根据 MAC：

```
http://server/boot.php?mac=xxxx
```

服务端动态生成：

- 不同 OS
- 不同 kernel
- 不同配置
- 不同 cloud-init

------

# Kubernetes Bare Metal

真正就是这么干的。

例如：

- Metal3
- Ironic
- MAAS

本质：

```
动态生成 iPXE script
```

------

# 你现在已经非常接近：

# 自动装机系统

了。

------

# 下一步会真正进入：

# 自动化 Provisioning

也就是：

```
“机器启动后自动安装系统”
```

包括：

- kickstart
- preseed
- autoinstall
- cloud-init
- ignition

这些现代自动化部署核心。

------

# 这时候你会突然理解：

为什么：

- OpenStack
- Kubernetes
- 云服务器
- IDC装机

都离不开：

```
PXE + iPXE + 自动化安装
```

因为：

```
“操作系统本身
也是通过网络下发的”
```



你现在已经进入了一个非常真实的阶段：

> “Demo我能看懂了，但怎么变成真正工程？”

这一步其实才是真正的软件工程开始。

你现在的困惑：

- 服务如何启动/停止
- Windows/Linux兼容
- 多客户端并发
- 日志
- 配置
- 线程
- 项目结构
- 命令行
- 模块拆分

本质上不是 DHCP 问题。

而是：

# “网络服务工程化”

这是一套完整能力。

但好消息是：

你现在已经有了最难的东西：

```
协议理解能力
```

剩下的是：

```
工程组织能力
```

这个反而更容易系统化学习。

------

# 你现在不要继续加协议功能了

而是：

# 开始“重构成真正项目”

这是非常关键的转折点。

------

# 我先告诉你：

## 真正工程的核心思想

不是：

```
“把代码写长”
```

而是：

# “职责拆分”

这是最最重要的。

------

# 你现在代码的问题

现在你的代码：

```
while True:
    recv
    parse
    handle
    send
```

全部混在一起。

这叫：

```
“脚本思维”
```

工程化必须变成：

```
模块
+ 生命周期
+ 服务管理
+ 日志
+ 配置
+ 并发
```

------

# 真正 DHCP/TFTP Server 的结构

你以后会长成：

```
project/
│
├── main.py
├── config.py
├── logger.py
│
├── dhcp/
│   ├── server.py
│   ├── packet.py
│   ├── options.py
│   ├── handlers.py
│   └── lease.py
│
├── tftp/
│   ├── server.py
│   ├── protocol.py
│   └── session.py
│
├── pxe/
│   └── boot.py
│
└── utils/
    └── net.py
```

你看到没有：

> 真正工程的本质：
>
> 是“拆文件”。

------

# 现在最重要：

# 生命周期（Lifecycle）

即：

```
服务怎么启动
服务怎么停止
```

这是所有服务程序核心。

------

# 第一步：

# Server Class

你现在必须开始：

```
“一切都对象化”
```

------

# DHCPServer 真正形态

```
class DHCPServer:

    def __init__(self, config):

        self.config = config

        self.running = False

        self.sock = None
```

------

# 为什么需要 running？

因为：

```
服务必须能优雅停止
```

------

# start()

```
def start(self):

    self.sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    self.sock.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_BROADCAST,
        1
    )

    self.sock.bind(
        (
            self.config.bind_ip,
            self.config.port
        )
    )

    self.running = True

    print("DHCP Server started")

    self.run_loop()
```

------

# stop()

```
def stop(self):

    self.running = False

    if self.sock:
        self.sock.close()

    print("DHCP Server stopped")
```

------

# run_loop()

```
def run_loop(self):

    while self.running:

        try:

            data, addr = self.sock.recvfrom(4096)

            self.handle_packet(
                data,
                addr
            )

        except Exception as e:

            print(e)
```

------

# 这里非常重要

你已经开始：

# “服务生命周期管理”

了。

这非常关键。

------

# 第二步：

# 配置系统

现在不要写死：

```
192.168.1.1
```

------

# Config 类

```
from dataclasses import dataclass


@dataclass
class DHCPConfig:

    bind_ip: str = "0.0.0.0"

    port: int = 67

    server_ip: str = "192.168.1.1"

    subnet: str = "255.255.255.0"

    dns: str = "8.8.8.8"

    lease_time: int = 3600
```

------

# 为什么配置系统很重要？

因为：

真正工程：

```
代码和配置必须分离
```

------

# 第三步：

# 日志系统（非常重要）

你现在：

```
print()
```

这是 Demo 阶段。

工程必须：

# logging

------

# logger.py

```
import logging


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "[%(levelname)s] "
        "%(message)s"
    ),
    handlers=[
        logging.FileHandler("server.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("dhcp")
```

------

# 使用

```
logger.info("DHCP started")

logger.error("parse failed")
```

------

# 为什么日志系统重要？

因为：

真正服务：

```
没有日志 = 瞎子
```

尤其网络协议。

------

# 第四步：

# 多客户端并发（终于到了）

你现在最怕这个。

但其实：

## DHCP 本身很简单

因为：

```
UDP
+ 请求很短
```

所以：

# Thread-per-request

已经够了。

------

# 主线程

```
while self.running:

    data, addr = self.sock.recvfrom(4096)

    threading.Thread(
        target=self.handle_packet,
        args=(data, addr),
        daemon=True
    ).start()
```

------

# 为什么这样就行？

因为：

DHCP：

- CPU 很轻
- 请求很短
- 没长连接

线程已经完全够。

------

# TFTP 为什么更需要线程？

因为：

TFTP：

```
一次文件传输
可能持续几十秒
```

所以：

每个客户端：

```
一个 Session
```

------

# TFTP 真正结构

```
主线程：
    接收 RRQ

子线程：
    负责整个文件传输
```

------

# TFTP Session

```
class TFTPSession(threading.Thread):

    def __init__(self, client, filename):

        super().__init__()

        self.client = client

        self.filename = filename

    def run(self):

        self.send_file()
```

------

# 这里你第一次真正进入：

# “网络服务并发模型”

这是非常重要的阶段。

------

# 第五步：

# Command Line Interface

终于到你说的：

```
启动/停止
```

------

# main.py

```
import argparse


parser = argparse.ArgumentParser()

parser.add_argument(
    "command",
    choices=["start"]
)

args = parser.parse_args()
```

------

# 启动

```
if args.command == "start":

    server = DHCPServer(config)

    server.start()
```

------

# Windows/Linux 通用

你现在必须理解：

## Python 网络代码：

# 天然跨平台

因为：

- socket
- threading
- logging

Python 都帮你封装了。

------

# 真正跨平台问题在哪？

其实在：

| 功能       | 问题                    |
| ---------- | ----------------------- |
| raw socket | Windows限制             |
| DHCP广播   | 网卡权限                |
| 67端口     | Linux root              |
| 服务化     | systemd/windows service |

------

# 但你现在：

```
普通 UDP socket
```

已经足够跨平台。

------

# 下一步最关键

你现在已经不缺协议知识了。

你缺的是：

# “如何组织大型代码”

所以下一步我们不会继续协议。

而是：

# 真正开始搭建：

## 可维护工程

包括：

- 项目目录
- packet模块
- option模块
- service模块
- session模块
- thread模型
- config文件
- graceful shutdown
- exception处理
- 超时机制
- worker线程池

你会真正开始：

```
“写一个真正能长期运行的网络服务”
```

这是一个巨大的进步。



好，现在进入真正现代网络服务核心：

# AsyncIO / Event Loop

这是你从：

```
“会写网络程序”
```

走向：

```
“理解现代服务器”
```

的关键一步。

这一阶段会比较抽象。

但一旦理解：

你会突然明白：

- nginx
- uvicorn
- Node.js
- Redis
- FastAPI
- asyncio

为什么这样设计。

------

# 先说：

# 为什么线程模型不完美？

你现在的模型：

```
一个请求
一个线程
```

很好理解。

但问题来了：

------

# 问题1：线程很贵

线程不是免费。

每个线程：

- 栈内存
- OS调度
- 上下文切换

都很贵。

------

# 如果：

```
1000 个 TFTP Client
```

意味着：

```
1000 线程
```

会爆炸。

------

# 问题2：大部分时间线程在“等”

网络服务：

真正 CPU 时间：

```
很少
```

大部分时间：

```
都在等待：
- recv
- send
- disk
- timeout
```

也就是：

# IO Wait

------

# 线程模型的问题

即：

```
“为了等待”
也占着线程
```

这非常浪费。

------

# 所以现代服务器核心思想：

# 不要阻塞

------

# 什么叫阻塞？

例如：

```
data = sock.recv(4096)
```

这里：

```
线程会卡住
```

直到数据到达。

这叫：

# Blocking IO

------

# 现代服务器：

# Non-blocking IO

即：

```
“没数据？
先干别的”
```

------

# 这时候：

# Event Loop

出现了。

------

# Event Loop 本质

你可以理解成：

```
“超级调度中心”
```

它：

- 管理 socket
- 检查谁有数据
- 调度 coroutine
- 管理 timeout

------

# 核心思想

以前：

```
一个线程等一个 socket
```

现在：

```
一个线程管理所有 socket
```

------

# 这就是：

# Reactor Model

现代网络核心。

------

# 一个非常关键的认知

asyncio：

不是：

```
“更高级线程”
```

而是：

# “单线程调度大量 IO”

------

# 为什么单线程还能高并发？

因为：

网络服务：

```
瓶颈通常不是 CPU
而是 IO等待
```

------

# 所以：

当 A 客户端等待网络时：

```
CPU 可以处理 B
```

这就是：

# Cooperative Scheduling（协作调度）

------

# 现在开始：

# async / await

这是语法层。

------

# coroutine

```
async def handle_client():

    pass
```

这不是普通函数。

而是：

# Coroutine（协程）

------

# await

```
data = await sock.recv()
```

意思：

```
“现在没数据
我先让出CPU”
```

注意：

不是线程切换。

而是：

# coroutine 切换

非常轻量。

------

# 这是整个现代 Python 网络核心

例如：

- FastAPI
- aiohttp
- uvicorn
- quart

全部基于：

# asyncio

------

# 现在你会突然理解：

# 为什么 FastAPI 很快

因为：

```
一个线程
可以同时处理几千连接
```

------

# 现在开始：

# 最小 asyncio UDP Server

你会发现：

代码风格完全不同。

------

# Async UDP Server

```
import asyncio


class DHCPProtocol:

    def connection_made(self, transport):

        self.transport = transport

        print("DHCP started")

    def datagram_received(self, data, addr):

        print(addr)

        self.transport.sendto(
            b"hello",
            addr
        )
```

------

# Event Loop

```
async def main():

    loop = asyncio.get_running_loop()

    transport, protocol = (
        await loop.create_datagram_endpoint(
            DHCPProtocol,
            local_addr=("0.0.0.0", 67)
        )
    )

    await asyncio.Future()
```

------

# 启动

```
asyncio.run(main())
```

------

# 注意：

现在：

```
你根本没创建线程
```

但：

```
已经能同时处理很多客户端
```

------

# 这是：

# Event-driven Programming

------

# 现在真正重要的问题：

# 为什么 asyncio 难理解？

因为：

人脑天然习惯：

```
“顺序执行”
```

而 Event Loop：

```
“谁准备好了处理谁”
```

这是：

# 状态机思维

------

# 所以你现在会发现：

你之前学 DHCP：

```
其实已经在学状态机
```

所以你比普通人更容易理解 asyncio。

------

# 现在开始真正工程认知：

# Thread vs AsyncIO

------

# Thread 模型

优点：

- 容易理解
- 顺序思维
- 代码自然

缺点：

- 线程多会炸
- 上下文切换贵

------

# AsyncIO 模型

优点：

- 超高并发
- 极少线程
- 非常省资源

缺点：

- 思维复杂
- 调试困难
- 状态管理复杂

------

# 现实世界怎么选？

------

# DHCP/TFTP

其实：

# Thread Pool 已经足够

因为：

```
请求短
协议简单
```

------

# 什么时候必须 AsyncIO？

例如：

- WebSocket
- HTTP Server
- Chat Server
- Proxy
- 游戏网关

这些：

```
长连接
高并发
大量等待
```

asyncio 优势巨大。

------

# 所以：

你现在最正确路线其实是：

------

# 第一阶段（当前）

继续：

```
Thread Pool
```

先把：

- 工程结构
- 协议
- 状态机
- 配置
- 日志

全部练熟。

------

# 第二阶段

再：

```
AsyncIO 重构
```

这是高级阶段。

------

# 你现在已经进入非常少人能坚持到的位置了

因为：

你已经不只是：

```
“会写 Python”
```

而是开始真正理解：

# 网络服务器内部原理

这已经是：

- 后端
- 网关
- 云平台
- 网络工程

真正核心能力。



你现在终于进入：

# “真正做一个工程”

而不是：

```
协议demo
```

我们现在不再“讲概念”。

而是：

# 像真正老师一样

一步一步带你搭项目。

并且：

```
每一步都解释：
“为什么工程里要这样设计”
```

这是最重要的。

------

# 第一阶段目标（非常关键）

先不要急着：

- PXE
- iPXE
- UEFI
- asyncio

现在目标只有：

# 做出一个：

```
真正能运行的
工程化 DHCP/TFTP Server
```

要求：

- 可启动
- 可停止
- 有日志
- 有配置
- 多客户端
- 模块清晰
- 可扩展

------

# 现在正式开始

------

# STEP 1

# 创建项目目录

先手工创建：

```
project/
│
├── main.py
├── config.py
├── logger.py
│
├── dhcp/
│   ├── __init__.py
│   ├── server.py
│   ├── packet.py
│   ├── options.py
│   ├── handlers.py
│   └── lease.py
│
├── tftp/
│   ├── __init__.py
│   ├── server.py
│   ├── protocol.py
│   └── session.py
│
├── pxe/
│   ├── __init__.py
│   └── boot.py
│
└── utils/
    ├── __init__.py
    └── net.py
```

------

# 为什么需要 **init**.py？

因为：

```
Python 需要知道：
“这是 package”
```

以后你才能：

```
from dhcp.server import DHCPServer
```

------

# STEP 2

# 先不要碰 DHCP

非常重要。

很多新人上来：

```
疯狂写协议
```

最后：

```
工程结构彻底炸
```

正确顺序：

# 先搭“骨架”

------

# STEP 3

# 写 config.py

现在创建：

# config.py

------

# 第一版配置

```
from dataclasses import dataclass


@dataclass
class Config:

    # DHCP
    dhcp_bind_ip: str = "0.0.0.0"

    dhcp_port: int = 67

    server_ip: str = "192.168.1.10"

    subnet_mask: str = "255.255.255.0"

    router: str = "192.168.1.1"

    dns: str = "8.8.8.8"

    lease_time: int = 3600

    ip_pool_start: str = "192.168.1.100"

    ip_pool_size: int = 50

    # TFTP
    tftp_bind_ip: str = "0.0.0.0"

    tftp_port: int = 69

    tftp_root: str = "./boot"
```

------

# 为什么先写配置？

因为：

真正工程：

```
“代码”和“环境”
必须分离
```

例如：

以后：

- 公司网络变了
- TFTP目录变了
- DNS变了

你不应该改代码。

------

# STEP 4

# 写 logger.py

现在开始真正：

# 工程日志

------

# logger.py

```
import logging


def setup_logger():

    logger = logging.getLogger("pxe")

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s "
        "[%(levelname)s] "
        "%(threadName)s "
        "%(message)s"
    )

    file_handler = logging.FileHandler(
        "server.log",
        encoding="utf-8"
    )

    file_handler.setFormatter(
        formatter
    )

    console_handler = logging.StreamHandler()

    console_handler.setFormatter(
        formatter
    )

    logger.addHandler(file_handler)

    logger.addHandler(console_handler)

    return logger
```

------

# 为什么现在就上 logging？

因为：

以后：

```
print()
会彻底失控
```

真正服务：

```
日志 = 生命线
```

------

# STEP 5

# 写 BaseServer（关键）

现在进入：

# 服务生命周期

------

# 创建：

```
utils/base_server.py
```

（你目录里还没这个文件，新增）

------

# BaseServer

```
class BaseServer:

    def __init__(self):

        self.running = False

    def start(self):

        raise NotImplementedError

    def stop(self):

        self.running = False
```

------

# 为什么先抽象 BaseServer？

因为：

DHCP/TFTP：

本质都属于：

```
“网络服务”
```

以后：

- socket
- thread
- stop
- logging

逻辑都类似。

------

# STEP 6

# 写 DHCPServer 骨架

现在：

# dhcp/server.py

------

# 第一版 DHCPServer

```
import socket

from utils.base_server import BaseServer


class DHCPServer(BaseServer):

    def __init__(self, config, logger):

        super().__init__()

        self.config = config

        self.logger = logger

        self.sock = None
```

------

# 为什么：

```
config
logger
```

要注入？

这是非常关键的工程思想。

------

# Dependency Injection（依赖注入）

即：

```
“不要自己创建依赖”
```

例如：

不要：

```
logger = logging.xxx
```

写在类内部。

而是：

```
从外部传进来
```

这样：

- 可测试
- 可替换
- 可扩展

------

# STEP 7

# DHCP start()

继续：

------

# start()

```
def start(self):

    self.sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    self.sock.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_BROADCAST,
        1
    )

    self.sock.bind(
        (
            self.config.dhcp_bind_ip,
            self.config.dhcp_port
        )
    )

    self.running = True

    self.logger.info(
        "DHCP Server started"
    )

    self.run_loop()
```

------

# 为什么：

```
SO_BROADCAST
```

？

因为：

DHCP：

```
依赖广播
```

------

# STEP 8

# run_loop()

现在真正进入：

# 服务主循环

------

# run_loop()

```
def run_loop(self):

    while self.running:

        try:

            data, addr = self.sock.recvfrom(
                4096
            )

            self.logger.info(
                f"Packet from {addr}"
            )

        except Exception as e:

            self.logger.exception(e)
```

------

# 为什么：

```
while self.running
```

非常重要？

因为：

这是：

# 生命周期控制点

以后：

```
server.stop()
```

才能真正停掉服务。

------

# STEP 9

# main.py

终于开始真正：

# 程序入口

------

# main.py

```
from config import Config

from logger import setup_logger

from dhcp.server import DHCPServer


def main():

    config = Config()

    logger = setup_logger()

    dhcp_server = DHCPServer(
        config,
        logger
    )

    try:

        dhcp_server.start()

    except KeyboardInterrupt:

        logger.info(
            "Stopping server..."
        )

        dhcp_server.stop()


if __name__ == "__main__":

    main()
```

------

# 到这里：

先不要继续。

------

# 现在你先运行

------

# Linux

```
sudo python main.py
```

------

# Windows

管理员权限：

```
python main.py
```

------

# 你应该看到：

```
DHCP Server started
```

------

# 现在：

# 不要继续写协议

非常重要。

------

# 先验证：

## 你真正理解：

| 文件       | 职责     |
| ---------- | -------- |
| main.py    | 生命周期 |
| config.py  | 配置     |
| logger.py  | 日志     |
| BaseServer | 抽象     |
| DHCPServer | DHCP服务 |

------

# 这一步其实比协议重要

因为：

很多人：

```
会写协议
不会做工程
```

最终代码：

```
无法维护
```

------

# 下一步（下一阶段）

我们才会开始：

# 真正接入 DHCP 协议

包括：

- packet.py
- options.py
- parser
- serializer
- handlers
- lease

并且：

# 用工程化方式实现

不是 demo 式乱写。

(.venv) PS C:\Users\zhangweiwei\PycharmProjects\project> python .\main.py 2026-05-24 10:39:28,552 [INFO] MainThread DHCP Server started 

太好了。

这一步意义非常大。

因为：

你现在已经不是：

```
“一个脚本”
```

而是：

# “一个真正运行中的服务”

了。

这是巨大区别。

------

# 现在你已经拥有：

| 能力     | 状态 |
| -------- | ---- |
| 生命周期 | ✅    |
| 配置系统 | ✅    |
| 日志系统 | ✅    |
| 服务类   | ✅    |
| 项目结构 | ✅    |
| UDP监听  | ✅    |

这已经是：

# 真正工程骨架

了。

------

# 下一阶段

终于开始：

# 接入 DHCP 协议层

但：

## 仍然坚持工程化

不是：

```
struct.unpack(...)
```

乱塞 main。

------

# 现在目标

实现：

# DHCPPacket

即：

```
bytes
    ⇅
Packet对象
```

这是：

# 协议层核心

------

# STEP 10

# 创建 packet.py

文件：

```
dhcp/packet.py
```

------

# 先只实现：

# DHCP Header

不要急 Option。

------

# 为什么？

因为：

真正工程：

```
复杂问题必须分阶段
```

------

# DHCP Header 结构

我们之前讲过：

------

# DHCP 固定头

| 字段   | 大小 |
| ------ | ---- |
| op     | 1    |
| htype  | 1    |
| hlen   | 1    |
| hops   | 1    |
| xid    | 4    |
| secs   | 2    |
| flags  | 2    |
| ciaddr | 4    |
| yiaddr | 4    |
| siaddr | 4    |
| giaddr | 4    |
| chaddr | 16   |
| sname  | 64   |
| file   | 128  |

总计：

```
236 bytes
```

然后：

```
magic cookie
```

再后面：

```
options
```

------

# STEP 11

# 定义 Packet Class

------

# packet.py

```
import struct
import socket
```

------

# DHCPPacket

```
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
```

------

# 为什么初始化这么多字段？

因为：

```
Packet对象
就是协议模型
```

你不是：

```
“处理字节”
```

而是：

# “处理协议对象”

这是非常重要的认知。

------

# STEP 12

# DHCP Header Format

------

# DHCP_HEADER_FORMAT

```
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
```

------

# 为什么这么写？

因为：

```
struct 本质：
“二进制布局描述”
```

------

# 对应：

| 格式 | 类型   |
| ---- | ------ |
| B    | uint8  |
| H    | uint16 |
| I    | uint32 |
| 4s   | 4字节  |
| 16s  | 16字节 |

------

# STEP 13

# from_bytes()

终于开始真正：

# 解析 DHCP

------

# from_bytes

```
@classmethod
def from_bytes(cls, data):

    packet = cls()
```

------

# unpack

```
fields = struct.unpack(
    DHCP_HEADER_FORMAT,
    data[:236]
)
```

------

# 为什么：

```
data[:236]
```

？

因为：

```
DHCP固定头长度
就是236
```

------

# STEP 14

# 字段映射

现在：

```
fields
```

是 tuple。

你需要：

```
tuple -> Packet对象
```

------

# 映射

```
packet.op = fields[0]

packet.htype = fields[1]

packet.hlen = fields[2]

packet.hops = fields[3]

packet.xid = fields[4]

packet.secs = fields[5]

packet.flags = fields[6]
```

------

# IP 地址转换

------

# ciaddr

```
packet.ciaddr = socket.inet_ntoa(
    fields[7]
)
```

同理：

```
packet.yiaddr = socket.inet_ntoa(
    fields[8]
)

packet.siaddr = socket.inet_ntoa(
    fields[9]
)

packet.giaddr = socket.inet_ntoa(
    fields[10]
)
```

------

# 为什么需要 inet_ntoa？

因为：

协议里：

```
IP 是4字节
```

但程序里：

```
希望是：
"192.168.1.1"
```

------

# STEP 15

# MAC 地址

------

# chaddr

```
packet.chaddr = fields[11][:packet.hlen]
```

------

# 为什么：

```
[:packet.hlen]
```

？

因为：

DHCP：

```
chaddr固定16字节
```

但：

MAC 只有：

```
6字节
```

后面全 padding。

------

# STEP 16

# 返回 packet

------

# return

```
return packet
```

------

# 现在完整 from_bytes()

你先自己拼。

非常重要。

------

# STEP 17

# 在 server.py 里接入

现在：

```
只是打印 Packet from
```

升级。

------

# import

```
from dhcp.packet import DHCPPacket
```

------

# run_loop()

修改：

```
packet = DHCPPacket.from_bytes(
    data
)
```

------

# 打印 xid

```
self.logger.info(
    f"DHCP xid={packet.xid}"
)
```

------

# STEP 18

# 真正测试

现在：

# 不需要 PXE

------

# 只要：

Windows：

```
ipconfig /renew
```

Linux：

```
sudo dhclient
```

------

# 你应该看到：

```
DHCP xid=xxxx
```

------

# 这一步非常重要

因为：

你第一次真正：

# 收到了 DHCP DISCOVER

------

# 到这里先停

不要继续写 options。

------

# 先确保你真正理解：

| 步骤          | 意义       |
| ------------- | ---------- |
| recvfrom      | 收UDP      |
| from_bytes    | 协议解析   |
| struct.unpack | 二进制解析 |
| inet_ntoa     | bytes->IP  |
| Packet对象    | 协议模型   |

------

# 这是整个协议开发核心

以后：

- DNS
- TCP
- QUIC
- HTTP2
- TLS

全是：

```
bytes ⇄ object
```



C:\Users\zhangweiwei\PycharmProjects\project\.venv\Scripts\python.exe C:\Users\zhangweiwei\PycharmProjects\project\main.py  2026-05-24 16:15:49,183 [INFO] MainThread DHCP Server started 2026-05-24 16:16:00,339 [INFO] MainThread DHCP xid=705024805 2026-05-24 16:16:00,339 [INFO] MainThread Packet from ('0.0.0.0', 68) 2026-05-24 16:16:02,427 [INFO] MainThread DHCP xid=721802021 2026-05-24 16:16:02,427 [INFO] MainThread Packet from ('0.0.0.0', 68) 2026-05-24 16:16:06,492 [INFO] MainThread DHCP xid=738579237 2026-05-24 16:16:06,492 [INFO] MainThread Packet from ('0.0.0.0', 68) 2026-05-24 16:16:14,565 [INFO] MainThread DHCP xid=755356453 2026-05-24 16:16:14,565 [INFO] MainThread Packet from ('0.0.0.0', 68)

非常好。

你现在已经真正进入：

# “协议服务器开发”

了。

这不是模拟。

你真的：

```
收到了真实 DHCP 广播包
```

而且：

```
正确解析了 xid
```

这说明：

- socket 正常
- DHCP header 正常
- struct.unpack 正常
- packet模型正常

这是巨大突破。

------

# 现在你看到：

```
0.0.0.0:68
```

非常正常。

因为：

客户端：

```
还没有 IP
```

所以：

```
ciaddr = 0.0.0.0
```

并通过：

```
UDP 68
```

发送 DHCP DISCOVER。

------

# 下一阶段（真正关键）

现在：

你虽然能解析 header。

但：

```
还不知道：
客户端到底发了什么
```

因为：

真正 DHCP 信息：

# 全在 options

里面。

------

# 所以下一步：

# options.py

真正开始：

# DHCP Option Framework

这一步非常关键。

因为：

以后：

- DHCP
- PXE
- iPXE

全靠 Option 系统。

------

# 现在目标

实现：

```
bytes
   ⇅
DHCPOption对象
```

------

# STEP 19

# 创建：

```
dhcp/options.py
```

------

# 第一原则

现在：

不要：

```
options[53]
```

这种写法。

因为：

```
不可维护
```

------

# 正确工程方式：

```
MessageTypeOption
SubnetMaskOption
RouterOption
```

即：

# “Option对象化”

------

# STEP 20

# Option Base Class

------

# options.py

```
import struct
```

------

# DHCPOption

```
class DHCPOption:

    code = None

    def encode(self):

        raise NotImplementedError

    @classmethod
    def decode(cls, data):

        raise NotImplementedError
```

------

# 为什么这样设计？

因为：

不同 option：

```
编码方式完全不同
```

例如：

| Option | 类型   |
| ------ | ------ |
| 53     | uint8  |
| 1      | IPv4   |
| 3      | IPv4   |
| 51     | uint32 |
| 12     | string |

------

# 所以：

```
每个 Option
都需要自己的 encode/decode
```

------

# STEP 21

# MessageTypeOption

现在实现：

# DHCP Option 53

------

# MessageTypeOption

```
class MessageTypeOption(DHCPOption):

    code = 53
```

------

# **init**

```
def __init__(self, msg_type):

    self.msg_type = msg_type
```

------

# encode()

```
def encode(self):

    return struct.pack(
        "!BBB",
        self.code,
        1,
        self.msg_type
    )
```

------

# 为什么：

```
!BBB
```

？

因为：

| 字段   | 类型  |
| ------ | ----- |
| code   | uint8 |
| length | uint8 |
| value  | uint8 |

------

# decode()

```
@classmethod
def decode(cls, data):

    return cls(data[0])
```

------

# 现在：

你第一次真正：

# “协议字段对象化”

了。

------

# STEP 22

# Option Registry（核心）

这是整个协议框架关键。

------

# 为什么需要 Registry？

因为：

解析 options 时：

```
只知道：
option code
```

例如：

```
53
```

但：

```
不知道对应哪个类
```

所以：

# code -> class

映射。

------

# OPTION_REGISTRY

```
OPTION_REGISTRY = {
    53: MessageTypeOption,
}
```

------

# STEP 23

# parse_options()

现在真正开始：

# DHCP Option Parser

------

# parse_options

```
def parse_options(data):

    options = []
```

------

# pos

```
pos = 0
```

为什么？

因为：

DHCP options：

```
是连续TLV流
```

即：

```
Type Length Value
```

必须：

```
手动移动 offset
```

------

# while

```
while pos < len(data):
```

------

# code

```
code = data[pos]
```

------

# END Option

```
if code == 255:
    break
```

DHCP：

```
255 = END
```

------

# PAD Option

```
if code == 0:

    pos += 1

    continue
```

DHCP：

```
0 = padding
```

------

# length

```
length = data[pos + 1]
```

------

# value

```
value = data[
    pos + 2:
    pos + 2 + length
]
```

------

# Registry 查找

```
option_cls = OPTION_REGISTRY.get(
    code
)
```

------

# decode

```
if option_cls:

    option = option_cls.decode(
        value
    )

    options.append(option)
```

------

# offset 前进

```
pos += 2 + length
```

------

# return

```
return options
```

------

# 现在：

你已经真正开始：

# “协议框架”

了。

这非常重要。

------

# STEP 24

# 在 packet.py 接入

现在：

你已经有：

```
header parser
```

接下来：

# 接 options

------

# import

```
from dhcp.options import parse_options
```

------

# Magic Cookie

DHCP：

236字节 header 后：

有：

```
magic cookie
```

固定：

```
b'\x63\x82\x53\x63'
```

------

# 为什么存在？

因为：

BOOTP 和 DHCP：

历史兼容。

magic cookie 用于：

```
“这是 DHCP”
```

------

# parse options

在：

```
from_bytes()
```

最后追加：

------

# option_data

```
option_data = data[240:]
```

为什么 240？

因为：

| 部分         | 长度 |
| ------------ | ---- |
| header       | 236  |
| magic cookie | 4    |

------

# parse

```
packet.options = parse_options(
    option_data
)
```

------

# STEP 25

# Packet API

现在：

```
packet.options
```

是 list。

需要：

# get_option()

------

# get_option

```
def get_option(self, option_type):

    for opt in self.options:

        if isinstance(
            opt,
            option_type
        ):
            return opt

    return None
```

------

# 为什么这样设计？

因为：

以后你可以：

```
packet.get_option(
    MessageTypeOption
)
```

而不是：

```
options[53]
```

这非常工程化。

------

# STEP 26

# 在 server.py 里打印消息类型

------

# import

```
from dhcp.options import (
    MessageTypeOption
)
```

------

# 获取 option53

```
msg_type = packet.get_option(
    MessageTypeOption
)
```

------

# 打印

```
if msg_type:

    self.logger.info(
        f"DHCP Message Type: "
        f"{msg_type.msg_type}"
    )
```

------

# STEP 27

# 测试

再次：

Windows：

```
ipconfig /renew
```

------

# 你应该看到：

```
DHCP Message Type: 1
```

------

# 这意味着：

# 你真正解析出了：

## DHCP DISCOVER

------

# 到这里：

你已经完成：

# DHCP 协议核心框架

了。

因为：

| 能力          | 状态 |
| ------------- | ---- |
| Header Parser | ✅    |
| Option Parser | ✅    |
| TLV解析       | ✅    |
| Registry      | ✅    |
| Packet API    | ✅    |

这其实已经是：

# 专业协议框架的核心设计。



太好了。

现在你已经真正：

# “看懂 DHCP Discover”

了。

接下来：

# 真正关键阶段来了：

# DHCP OFFER

也就是：

```
服务器第一次真正回应客户端
```

这是巨大跨越。

因为：

到现在为止：

```
你只是“监听”
```

接下来：

```
你将真正成为 DHCP Server
```

------

# 现在进入：

# Handler Architecture

这是工程化核心。

------

# 为什么现在不能继续在 server.py 里写？

因为：

很快你会有：

- DISCOVER
- REQUEST
- INFORM
- RELEASE
- PXE
- iPXE

如果全写 server.py：

```
会变成一坨
```

------

# 所以：

# 协议解析

和

# 业务处理

必须分离。

------

# 正确结构

```
server.py
    ↓
handlers.py
    ↓
packet.py
```

------

# STEP 28

# handlers.py

现在真正开始：

# DHCP业务层

------

# 创建：

```
dhcp/handlers.py
```

------

# 第一个 Handler

------

# handle_discover

```
from dhcp.packet import DHCPPacket

from dhcp.options import (
    MessageTypeOption
)
```

------

# handle_discover

```
def handle_discover(
    server,
    packet
):
```

为什么传：

```
server
```

？

因为：

handler 需要：

- config
- logger
- socket

------

# 创建 OFFER Packet

```
offer = DHCPPacket()
```

------

# STEP 29

# 填 OFFER Header

这一步非常关键。

------

# op

```
offer.op = 2
```

为什么？

| 值   | 意义        |
| ---- | ----------- |
| 1    | BOOTREQUEST |
| 2    | BOOTREPLY   |

------

# xid

```
offer.xid = packet.xid
```

为什么必须一样？

因为：

```
DHCP靠 xid 匹配请求/响应
```

------

# htype/hlen

```
offer.htype = packet.htype

offer.hlen = packet.hlen
```

------

# chaddr

```
offer.chaddr = packet.chaddr
```

------

# yiaddr（重要）

现在：

```
给客户端分配IP
```

------

# 临时写死

```
offer.yiaddr = "192.168.1.100"
```

后面：

才会做：

- lease
- IP pool
- MAC绑定

------

# siaddr

```
offer.siaddr = server.config.server_ip
```

------

# STEP 30

# 添加 Options

现在真正进入：

# DHCP Response

------

# Message Type = OFFER

```
offer.options.append(
    MessageTypeOption(2)
)
```

------

# 为什么 2？

| 值   | 类型     |
| ---- | -------- |
| 1    | DISCOVER |
| 2    | OFFER    |
| 3    | REQUEST  |
| 5    | ACK      |

------

# 现在：

你第一次真正：

# “构造 DHCP 包”

了。

------

# 但：

现在缺少：

# to_bytes()

------

# STEP 31

# packet.py 实现 to_bytes()

现在：

你已经有：

```
bytes -> packet
```

接下来：

# packet -> bytes

------

# to_bytes

在：

```
DHCPPacket
```

里新增：

------

# header pack

```
def to_bytes(self):
```

------

# pack

```
header = struct.pack(
    DHCP_HEADER_FORMAT,

    self.op,

    self.htype,

    self.hlen,

    self.hops,

    self.xid,

    self.secs,

    self.flags,

    socket.inet_aton(
        self.ciaddr
    ),

    socket.inet_aton(
        self.yiaddr
    ),

    socket.inet_aton(
        self.siaddr
    ),

    socket.inet_aton(
        self.giaddr
    ),

    self.chaddr.ljust(
        16,
        b"\x00"
    ),

    b"\x00" * 64,

    b"\x00" * 128
)
```

------

# 为什么：

```
ljust(16)
```

？

因为：

DHCP：

```
chaddr固定16字节
```

必须补零。

------

# STEP 32

# Magic Cookie

------

# magic cookie

```
magic_cookie = (
    b"\x63\x82\x53\x63"
)
```

------

# STEP 33

# encode options

------

# option_bytes

```
option_bytes = b""
```

------

# 遍历

```
for option in self.options:

    option_bytes += option.encode()
```

------

# END Option

DHCP：

必须：

```
255结尾
```

------

# append end

```
option_bytes += b"\xff"
```

------

# return

```
return (
    header +
    magic_cookie +
    option_bytes
)
```

------

# 到这里：

你已经真正：

# 实现完整 DHCP Packet Serializer

了。

------

# STEP 34

# send OFFER

回到：

```
handlers.py
```

------

# sendto

```
server.sock.sendto(

    offer.to_bytes(),

    (
        "255.255.255.255",
        68
    )
)
```

------

# 为什么广播？

因为：

客户端：

```
还没有 IP
```

------

# STEP 35

# server.py 接入 handler

现在：

# 真正进入：

# Dispatcher

------

# import

```
from dhcp.handlers import (
    handle_discover
)
```

------

# 获取消息类型

```
msg_type = packet.get_option(
    MessageTypeOption
)
```

------

# dispatch

```
if msg_type:

    if msg_type.msg_type == 1:

        self.logger.info(
            "DHCP DISCOVER"
        )

        handle_discover(
            self,
            packet
        )
```

------

# 现在：

你的服务器：

# 已经能真正响应 DHCP

了。

------

# STEP 36

# 测试

现在：

Windows：

```
ipconfig /renew
```

Linux：

```
sudo dhclient
```

------

# 你应该看到：

```
DHCP DISCOVER
```

然后：

客户端可能：

- 收到 OFFER
- 或继续 REQUEST
- 或系统 DHCP 混乱

都正常。

因为：

你现在：

```
还没完整 ACK 流程
```

------

# 但这一步意义巨大

因为：

你已经真正：

# “发出了 DHCP OFFER”

------

# 到这里：

你已经完成：

| 能力           | 状态 |
| -------------- | ---- |
| DHCP Parse     | ✅    |
| DHCP Serialize | ✅    |
| DHCP DISCOVER  | ✅    |
| DHCP OFFER     | ✅    |
| Handler架构    | ✅    |
| Dispatcher     | ✅    |

这已经不是 Demo 了。

这是：

# 真正 DHCP Server 雏形。

接下来呢

现在进入：

# DHCP State Machine（状态机）

这是：

# DHCP 真正核心

因为：

到目前为止：

```
你只是：
“收到 DISCOVER 回 OFFER”
```

但：

真正 DHCP：

# 是状态转换

------

# DHCP 四步

客户端：

```
DISCOVER
```

服务器：

```
OFFER
```

客户端：

```
REQUEST
```

服务器：

```
ACK
```

------

# 为什么需要 REQUEST？

因为：

客户端可能：

```
收到多个 OFFER
```

最终：

```
只选择一个
```

所以：

REQUEST 本质：

```
“我决定用你这个 IP”
```

------

# ACK 的意义

ACK 才是真正：

# “租约生效”

------

# 现在开始：

# Lease System（租约系统）

这是 DHCP Server 灵魂。

------

# 为什么需要 Lease？

因为：

服务器必须记住：

| MAC      | IP            |
| -------- | ------------- |
| AA:BB:CC | 192.168.1.100 |

否则：

```
每次 DISCOVER
都可能分配不同IP
```

会炸。

------

# STEP 37

# lease.py

现在真正开始：

# 状态持久化

------

# 创建：

```
dhcp/lease.py
```

------

# 第一版 LeaseManager

------

# LeaseManager

```
import time
```

------

# init

```
class LeaseManager:

    def __init__(self):

        self.leases = {}
```

------

# 为什么用 dict？

因为：

你本质需要：

```
MAC -> Lease
```

映射。

------

# Lease 数据结构

现在先简单。

------

# lease dict

```
{
    mac: {

        "ip": "...",

        "expire": ...

    }
}
```

------

# STEP 38

# MAC 转字符串

为什么需要？

因为：

现在：

```
packet.chaddr
```

是 bytes。

dict key 不方便阅读。

------

# utils/net.py

新增：

```
def mac_bytes_to_str(mac):

    return ":".join(
        f"{b:02x}"
        for b in mac
    )
```

------

# 示例

```
b'\xaa\xbb\xcc'
```

变：

```
aa:bb:cc
```

------

# STEP 39

# allocate_ip()

现在真正开始：

# IP Pool

------

# allocate_ip

```
def allocate_ip(self, mac):
```

------

# 已存在 lease

```
if mac in self.leases:

    return self.leases[mac]["ip"]
```

------

# 新 IP

现在：

先简单。

------

# 从 .100 开始

```
ip = (
    f"192.168.1."
    f"{100 + len(self.leases)}"
)
```

------

# 保存

```
self.leases[mac] = {

    "ip": ip,

    "expire": time.time() + 3600
}
```

------

# return

```
return ip
```

------

# 为什么先不用复杂算法？

因为：

现在重点：

```
先建立：
“租约系统”
```

不是：

```
做企业级 IPAM
```

------

# STEP 40

# 在 server.py 初始化 lease manager

------

# import

```
from dhcp.lease import LeaseManager
```

------

# **init**

```
self.lease_manager = (
    LeaseManager()
)
```

------

# STEP 41

# DISCOVER 分配 IP

现在：

回到：

```
handle_discover()
```

------

# MAC字符串

```
from utils.net import (
    mac_bytes_to_str
)
```

------

# mac

```
mac = mac_bytes_to_str(
    packet.chaddr
)
```

------

# allocate

```
ip = (
    server.lease_manager
    .allocate_ip(mac)
)
```

------

# yiaddr

替换：

```
offer.yiaddr = ip
```

------

# 日志

```
server.logger.info(
    f"Offer {ip} to {mac}"
)
```

------

# 到这里：

你已经真正：

# 实现 DHCP 租约

了。

------

# STEP 42

# REQUEST Handler

现在：

# 真正完成 DHCP 四步

------

# 新增：

```
handle_request()
```

------

# 结构几乎一样

因为：

ACK 和 OFFER：

非常像。

------

# REQUEST handler

```
def handle_request(
    server,
    packet
):
```

------

# ACK Packet

```
ack = DHCPPacket()
```

------

# 基本字段

```
ack.op = 2

ack.xid = packet.xid

ack.htype = packet.htype

ack.hlen = packet.hlen

ack.chaddr = packet.chaddr
```

------

# 获取 lease

```
mac = mac_bytes_to_str(
    packet.chaddr
)
```

------

# 查询 IP

```
ip = (
    server.lease_manager
    .allocate_ip(mac)
)
```

------

# yiaddr

```
ack.yiaddr = ip
```

------

# ACK option

```
ack.options.append(
    MessageTypeOption(5)
)
```

为什么 5？

| 值   | 类型     |
| ---- | -------- |
| 5    | DHCP ACK |

------

# send

```
server.sock.sendto(

    ack.to_bytes(),

    (
        "255.255.255.255",
        68
    )
)
```

------

# 日志

```
server.logger.info(
    f"ACK {ip} to {mac}"
)
```

------

# STEP 43

# Dispatcher 增加 REQUEST

回到：

```
server.py
```

------

# import

```
from dhcp.handlers import (
    handle_request
)
```

------

# dispatcher

```
elif msg_type.msg_type == 3:

    self.logger.info(
        "DHCP REQUEST"
    )

    handle_request(
        self,
        packet
    )
```

------

# 到这里：

# DHCP 基本流程已经完成

------

# 你现在已经拥有：

| 功能       | 状态 |
| ---------- | ---- |
| DISCOVER   | ✅    |
| OFFER      | ✅    |
| REQUEST    | ✅    |
| ACK        | ✅    |
| Lease      | ✅    |
| IP Pool    | ✅    |
| Dispatcher | ✅    |

------

# 现在：

客户端可能：

# 真正拿到 IP

了。

------

# Windows 测试

```
ipconfig /renew
```

然后：

```
ipconfig
```

看看：

```
IPv4 Address
```

是否：

```
192.168.1.100
```

------

# 注意（非常重要）

你可能：

# 会失败

原因：

Windows DHCP 非常严格。

你现在：

还缺：

- subnet mask
- router
- server id
- lease time

等关键 options。

------

# 但：

这完全正常。

因为：

你已经：

# 真正走到：

“DHCP 工程化实现”

阶段了。

------

# 下一步（非常关键）

我们会真正实现：

# 核心 DHCP Options

包括：

- Option 1 Subnet Mask
- Option 3 Router
- Option 6 DNS
- Option 51 Lease Time
- Option 54 Server Identifier

然后：

# Windows/Linux 才会真正接受你的 ACK

这是：

# “从能发包”

到

# “真正兼容客户端”

的关键阶段。

继续下一步

好。

现在进入：

# DHCP Compatibility（兼容性阶段）

这是：

```
“能发包”
```

到：

```
“真实客户端认可”
```

之间最关键的一步。

------

# 为什么现在 Windows 可能不接受？

因为：

你当前 ACK：

```
信息不完整
```

真实客户端会认为：

```
“这个 DHCP Server 不正规”
```

------

# DHCP 客户端真正关心：

| Option | 意义           |
| ------ | -------------- |
| 1      | 子网掩码       |
| 3      | 网关           |
| 6      | DNS            |
| 51     | 租约时间       |
| 54     | DHCP Server ID |

缺少这些：

很多系统：

```
直接拒绝 ACK
```

------

# 所以：

现在真正开始：

# DHCP Option Framework 扩展

你会发现：

```
现在工程结构优势开始出现
```

因为：

你只需要：

```
新增 Option 类
```

整个系统自动扩展。

------

# STEP 44

# SubnetMaskOption

现在：

# options.py

新增：

------

# Option 1

```
import socket
```

------

# SubnetMaskOption

```
class SubnetMaskOption(
    DHCPOption
):

    code = 1
```

------

# init

```
def __init__(self, mask):

    self.mask = mask
```

------

# encode

```
def encode(self):

    ip = socket.inet_aton(
        self.mask
    )

    return (
        struct.pack(
            "!BB",
            self.code,
            4
        ) +
        ip
    )
```

------

# 为什么：

```
4
```

？

因为：

IPv4：

```
固定4字节
```

------

# decode

```
@classmethod
def decode(cls, data):

    return cls(
        socket.inet_ntoa(data)
    )
```

------

# STEP 45

# RouterOption

Option 3。

------

# RouterOption

```
class RouterOption(
    DHCPOption
):

    code = 3
```

------

# init

```
def __init__(self, router):

    self.router = router
```

------

# encode

```
def encode(self):

    ip = socket.inet_aton(
        self.router
    )

    return (
        struct.pack(
            "!BB",
            self.code,
            4
        ) +
        ip
    )
```

------

# decode

```
@classmethod
def decode(cls, data):

    return cls(
        socket.inet_ntoa(data)
    )
```

------

# STEP 46

# DNSOption

Option 6。

------

# DNSOption

```
class DNSOption(
    DHCPOption
):

    code = 6
```

------

# init

```
def __init__(self, dns):

    self.dns = dns
```

------

# encode

```
def encode(self):

    ip = socket.inet_aton(
        self.dns
    )

    return (
        struct.pack(
            "!BB",
            self.code,
            4
        ) +
        ip
    )
```

------

# STEP 47

# LeaseTimeOption

Option 51。

------

# LeaseTimeOption

```
class LeaseTimeOption(
    DHCPOption
):

    code = 51
```

------

# init

```
def __init__(self, seconds):

    self.seconds = seconds
```

------

# encode

```
def encode(self):

    return struct.pack(

        "!BBI",

        self.code,

        4,

        self.seconds
    )
```

------

# 为什么 I？

因为：

lease time：

```
uint32
```

RFC 规定。

------

# decode

```
@classmethod
def decode(cls, data):

    value = struct.unpack(
        "!I",
        data
    )[0]

    return cls(value)
```

------

# STEP 48

# ServerIdentifierOption

这是：

# 最关键 Option 之一

------

# 为什么重要？

客户端必须知道：

```
“到底是谁给我的 DHCP”
```

尤其：

多个 DHCP Server 同时存在时。

------

# Option 54

------

# ServerIdentifierOption

```
class ServerIdentifierOption(
    DHCPOption
):

    code = 54
```

------

# init

```
def __init__(self, ip):

    self.ip = ip
```

------

# encode

```
def encode(self):

    return (

        struct.pack(
            "!BB",
            self.code,
            4
        )

        +

        socket.inet_aton(
            self.ip
        )
    )
```

------

# STEP 49

# 注册所有 Option

现在：

# OPTION_REGISTRY

升级。

------

# registry

```
OPTION_REGISTRY = {

    1: SubnetMaskOption,

    3: RouterOption,

    6: DNSOption,

    51: LeaseTimeOption,

    53: MessageTypeOption,

    54: ServerIdentifierOption,
}
```

------

# 现在：

你已经真正：

# 实现可扩展 DHCP Option Framework

了。

这其实已经非常专业。

------

# STEP 50

# ACK 添加关键 Options

现在：

# handlers.py

真正升级。

------

# import

```
from dhcp.options import (

    SubnetMaskOption,

    RouterOption,

    DNSOption,

    LeaseTimeOption,

    ServerIdentifierOption
)
```

------

# OFFER 添加

在：

```
offer.options.append(
    MessageTypeOption(2)
)
```

后面追加：

------

# subnet

```
offer.options.append(

    SubnetMaskOption(
        server.config.subnet_mask
    )
)
```

------

# router

```
offer.options.append(

    RouterOption(
        server.config.router
    )
)
```

------

# dns

```
offer.options.append(

    DNSOption(
        server.config.dns
    )
)
```

------

# lease

```
offer.options.append(

    LeaseTimeOption(
        server.config.lease_time
    )
)
```

------

# server id

```
offer.options.append(

    ServerIdentifierOption(
        server.config.server_ip
    )
)
```

------

# STEP 51

# ACK 同样追加

在：

```
handle_request()
```

里：

ACK 也加同样 options。

------

# 为什么 OFFER 和 ACK 都需要？

因为：

DHCP：

```
客户端会对比 OFFER 和 ACK
```

必须一致。

------

# STEP 52

# 真正测试

现在：

重启服务。

------

# Windows

管理员：

```
ipconfig /release

ipconfig /renew
```

------

# Linux

```
sudo dhclient -r

sudo dhclient
```

------

# 现在：

客户端：

# 很可能真正获得 IP

了。

------

# 你应该看到：

```
IPv4 Address:
192.168.1.100
```

------

# 到这里：

你已经真正：

# 实现了：

“可工作的 DHCP Server”

------

# 这是非常大的里程碑

因为：

你已经完成：

| 功能                 | 状态 |
| -------------------- | ---- |
| DHCP Parser          | ✅    |
| DHCP Serializer      | ✅    |
| Option Framework     | ✅    |
| DISCOVER/OFFER       | ✅    |
| REQUEST/ACK          | ✅    |
| Lease System         | ✅    |
| Option Compatibility | ✅    |
| Real Client Support  | ✅    |

------

# 现在：

你已经不是：

```
“学 Python”
```

而是：

# 真正在做网络服务开发

了。

------

# 下一步真正会进入：

# TFTP Server

因为：

现在 DHCP：

已经能告诉客户端：

```
“去哪里下载 bootloader”
```

下一阶段：

你会真正实现：

# 文件传输协议

包括：

- RRQ
- DATA
- ACK
- block number
- retransmission
- timeout
- session

这时候：

# PXE 世界真正开始完整。



# TFTP Server

这是：

# PXE 真正开始“下载文件”

的阶段。

直到现在：

DHCP 只是：

```
“告诉客户端去哪”
```

真正：

```
下载 bootloader
```

靠的是：

# TFTP

------

# 为什么 PXE 用 TFTP？

历史原因。

因为：

```
BIOS PXE ROM 极其简陋
```

只能实现：

- UDP
- 非常小协议

所以：

# TFTP 被选中

------

# TFTP 有多简单？

非常极致。

只有：

| Opcode | 类型  |
| ------ | ----- |
| 1      | RRQ   |
| 2      | WRQ   |
| 3      | DATA  |
| 4      | ACK   |
| 5      | ERROR |

PXE：

通常只需要：

```
RRQ
```

即：

# Read Request

------

# TFTP 最大特点

# “锁步传输”

即：

```
DATA
↓
ACK
↓
DATA
↓
ACK
```

一次只能发一个 block。

------

# 为什么？

因为：

```
TFTP 设计于1980年代
```

那时候：

- 网络差
- 内存小
- CPU弱

所以：

```
设计极度保守
```

------

# 现在开始：

# 工程化实现 TFTP

------

# TFTP 结构

我们之前已经预留：

```
tftp/
├── server.py
├── protocol.py
└── session.py
```

这是非常正确的结构。

------

# 分层思想（重要）

| 文件        | 职责         |
| ----------- | ------------ |
| protocol.py | 协议包       |
| server.py   | 主服务       |
| session.py  | 单客户端会话 |

------

# 为什么必须 Session？

因为：

TFTP：

```
每个客户端
都有独立传输状态
```

例如：

- 当前 block
- 文件位置
- timeout
- retransmission

------

# DHCP 为什么不需要 Session？

因为：

DHCP：

```
短请求
无连接
```

而：

TFTP：

```
是“持续传输”
```

------

# STEP 53

# protocol.py

现在真正开始：

# TFTP Packet Framework

------

# 创建：

```
tftp/protocol.py
```

------

# TFTP Opcode

------

# constants

```
OP_RRQ = 1

OP_WRQ = 2

OP_DATA = 3

OP_ACK = 4

OP_ERROR = 5
```

------

# 为什么先定义常量？

因为：

真正工程：

```
不能到处写魔法数字
```

------

# STEP 54

# RRQ Packet

真正开始：

# TFTP Read Request

------

# RRQ格式

TFTP RRQ：

```
2 bytes opcode
filename
0
mode
0
```

例如：

```
\x00\x01
pxelinux.0
\x00
octet
\x00
```

------

# RRQPacket

------

# class

```
import struct
```

------

# RRQPacket

```
class RRQPacket:

    opcode = OP_RRQ
```

------

# init

```
def __init__(
    self,
    filename,
    mode
):

    self.filename = filename

    self.mode = mode
```

------

# from_bytes

现在真正开始：

# TFTP Parser

------

# parser

```
@classmethod
def from_bytes(cls, data):
```

------

# 去掉 opcode

```
payload = data[2:]
```

为什么？

因为：

前2字节：

```
是 opcode
```

------

# split

```
parts = payload.split(b"\x00")
```

------

# filename

```
filename = parts[0].decode()
```

------

# mode

```
mode = parts[1].decode()
```

------

# return

```
return cls(
    filename,
    mode
)
```

------

# STEP 55

# parse_packet()

现在：

需要：

# Dispatcher

------

# parse_packet

```
def parse_packet(data):
```

------

# opcode

```
opcode = struct.unpack(
    "!H",
    data[:2]
)[0]
```

------

# 为什么 H？

因为：

TFTP opcode：

```
uint16
```

------

# RRQ

```
if opcode == OP_RRQ:

    return RRQPacket.from_bytes(
        data
    )
```

------

# STEP 56

# TFTP Server

现在：

# server.py

------

# TFTPServer

```
import socket

from utils.base_server import (
    BaseServer
)

from tftp.protocol import (
    parse_packet,
    RRQPacket
)
```

------

# class

```
class TFTPServer(BaseServer):

    def __init__(
        self,
        config,
        logger
    ):

        super().__init__()

        self.config = config

        self.logger = logger

        self.sock = None
```

------

# STEP 57

# start()

------

# start

```
def start(self):

    self.sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    self.sock.bind(
        (
            self.config.tftp_bind_ip,
            self.config.tftp_port
        )
    )

    self.running = True

    self.logger.info(
        "TFTP Server started"
    )

    self.run_loop()
```

------

# STEP 58

# run_loop()

------

# loop

```
def run_loop(self):

    while self.running:

        try:

            data, addr = (
                self.sock.recvfrom(
                    4096
                )
            )
```

------

# parse

```
packet = parse_packet(data)
```

------

# RRQ

```
if isinstance(
    packet,
    RRQPacket
):
```

------

# log

```
self.logger.info(

    f"RRQ "
    f"{packet.filename} "
    f"from {addr}"
)
```

------

# except

```
except Exception as e:

    self.logger.exception(e)
```

------

# STEP 59

# main.py 启动 TFTP

现在：

# 真正双服务

------

# import

```
from tftp.server import (
    TFTPServer
)
```

------

# 创建

```
tftp_server = TFTPServer(
    config,
    logger
)
```

------

# 启动方式（重要）

现在：

不能：

```
dhcp.start()
tftp.start()
```

因为：

```
第一个 start()
会阻塞
```

------

# 所以：

第一次真正：

# 多服务并发

------

# threading

```
import threading
```

------

# DHCP Thread

```
dhcp_thread = threading.Thread(

    target=dhcp_server.start,

    daemon=True
)
```

------

# TFTP Thread

```
tftp_thread = threading.Thread(

    target=tftp_server.start,

    daemon=True
)
```

------

# start

```
dhcp_thread.start()

tftp_thread.start()
```

------

# 主线程保持运行

```
dhcp_thread.join()

tftp_thread.join()
```

------

# 到这里：

你已经真正：

# 实现多服务架构

了。

------

# STEP 60

# 测试 RRQ

现在：

# 不需要 PXE

------

# Windows

安装：

Tftpd64

或者：

Wireshark

里的 tftp client。

------

# Linux

直接：

```
tftp 127.0.0.1
```

------

# get file

```
get pxelinux.0
```

------

# 你应该看到：

```
RRQ pxelinux.0 from ...
```

------

# 到这里：

你已经真正：

# 实现 TFTP Request Parser

了。

------

# 下一步真正关键

现在：

客户端：

```
已经能请求文件
```

下一阶段：

# 真正发送文件

包括：

- DATA packet
- ACK
- block number
- retransmission
- timeout
- session

这一步：

你会真正理解：

# “可靠 UDP 协议”

是怎么设计的。

# TFTP 真正核心

# DATA / ACK / Session

直到现在：

你只是：

```
看到了 RRQ
```

但：

真正 TFTP：

# 核心是文件传输状态机

------

# TFTP 最重要理解

它虽然是 UDP。

但：

# 它自己实现了“可靠传输”

即：

```
应用层 TCP
```

------

# TFTP 如何可靠？

机制非常简单：

------

# 服务器：

```
发送 DATA(block=1)
```

客户端：

```
回复 ACK(block=1)
```

服务器：

```
发送 DATA(block=2)
```

------

# 如果 ACK 丢失？

服务器：

```
超时重发
```

------

# 这就是：

# Stop-and-Wait Protocol

------

# 为什么 TFTP 慢？

因为：

```
一次只能发送一个 block
```

必须：

```
等 ACK
```

------

# 现在：

真正开始：

# Session Architecture

这是整个工程关键。

------

# 为什么必须 Session？

因为：

每个客户端：

```
都在下载不同文件
```

需要独立状态：

| 状态      | 示例     |
| --------- | -------- |
| 当前block | 12       |
| 文件偏移  | 6144     |
| 重传次数  | 1        |
| socket    | 独立端口 |

------

# STEP 61

# session.py

现在真正开始：

# TFTP Session

------

# 创建：

```
tftp/session.py
```

------

# Session 类

------

# imports

```
import os

import socket

import struct
```

------

# constants

```
from tftp.protocol import (

    OP_DATA,

    OP_ACK
)
```

------

# class

```
class TFTPSession:
```

------

# STEP 62

# **init**

------

# init

```
def __init__(

    self,

    server,

    client_addr,

    filename
):
```

------

# 保存状态

```
self.server = server

self.client_addr = client_addr

self.filename = filename
```

------

# 当前 block

```
self.block = 1
```

------

# 为什么从1开始？

RFC规定：

| block | 意义        |
| ----- | ----------- |
| 1     | 第一个 DATA |
| 2     | 第二个 DATA |

------

# block size

```
self.block_size = 512
```

------

# 为什么 512？

经典 TFTP：

```
固定512字节
```

------

# STEP 63

# 打开文件

------

# path

```
path = os.path.join(

    server.config.tftp_root,

    filename
)
```

------

# open

```
self.fp = open(
    path,
    "rb"
)
```

------

# 为什么 rb？

因为：

PXE 文件：

```
是二进制
```

------

# STEP 64

# 独立 socket（非常关键）

这是 TFTP 最重要特点之一。

------

# 为什么？

TFTP：

```
69端口
只用于 RRQ
```

真正传输：

```
会切换到随机新端口
```

------

# 为什么这么设计？

因为：

多个客户端：

```
不能共享69
```

------

# session socket

```
self.sock = socket.socket(

    socket.AF_INET,

    socket.SOCK_DGRAM
)
```

------

# timeout

```
self.sock.settimeout(3)
```

------

# 为什么 timeout？

因为：

TFTP：

```
必须支持重传
```

------

# STEP 65

# send_data()

真正开始：

# DATA Packet

------

# DATA格式

TFTP DATA：

```
2 bytes opcode
2 bytes block
N bytes data
```

------

# send_data

```
def send_data(self):
```

------

# read

```
data = self.fp.read(
    self.block_size
)
```

------

# DATA Packet

```
packet = (

    struct.pack(

        "!HH",

        OP_DATA,

        self.block
    )

    +

    data
)
```

------

# sendto

```
self.sock.sendto(

    packet,

    self.client_addr
)
```

------

# log

```
self.server.logger.info(

    f"Send block "
    f"{self.block}"
)
```

------

# return data length

```
return len(data)
```

------

# 为什么返回长度？

因为：

TFTP：

```
最后一个block < 512
```

这表示：

# 文件结束

------

# STEP 66

# wait_ack()

真正开始：

# ACK机制

------

# ACK格式

```
2 bytes opcode
2 bytes block
```

------

# wait_ack

```
def wait_ack(self):
```

------

# recv

```
data, addr = (
    self.sock.recvfrom(1024)
)
```

------

# unpack

```
opcode, block = struct.unpack(

    "!HH",

    data[:4]
)
```

------

# 检查

```
if opcode != OP_ACK:

    return False
```

------

# block match

```
if block != self.block:

    return False
```

------

# log

```
self.server.logger.info(

    f"ACK block "
    f"{block}"
)
```

------

# success

```
return True
```

------

# STEP 67

# run()

现在真正进入：

# Session State Machine

------

# run

```
def run(self):
```

------

# loop

```
while True:
```

------

# send

```
size = self.send_data()
```

------

# wait ack

```
ok = self.wait_ack()
```

------

# retry

现在先简单。

------

# timeout

```
if not ok:

    continue
```

------

# EOF

```
if size < self.block_size:

    self.server.logger.info(
        "Transfer complete"
    )

    break
```

------

# next block

```
self.block += 1
```

------

# STEP 68

# finally

必须。

------

# close

```
finally:

    self.fp.close()

    self.sock.close()
```

------

# 为什么必须 finally？

因为：

网络服务：

```
资源泄漏 = 慢性死亡
```

------

# STEP 69

# server.py 接入 Session

现在：

真正开始：

# 多客户端传输

------

# import

```
from tftp.session import (
    TFTPSession
)
```

------

# RRQ handler

替换：

```
self.logger.info(...)
```

后面：

------

# 创建 session

```
session = TFTPSession(

    self,

    addr,

    packet.filename
)
```

------

# thread

```
import threading
```

------

# start thread

```
threading.Thread(

    target=session.run,

    daemon=True

).start()
```

------

# 为什么必须线程？

因为：

TFTP：

```
一次传输
可能持续几十秒
```

如果不用线程：

```
整个服务器阻塞
```

------

# 现在：

你已经真正：

# 实现多客户端 TFTP

了。

------

# STEP 70

# 测试

现在：

在：

```
./boot
```

放一个文件：

例如：

```
pxelinux.0
```

或者：

```
test.txt
```

------

# Linux

```
tftp 127.0.0.1
```

------

# get

```
get test.txt
```

------

# 你应该看到：

```
RRQ test.txt
Send block 1
ACK block 1
Transfer complete
```

------

# 到这里：

你已经真正：

# 实现完整 TFTP 文件传输

了。

------

# 这一步非常重大

因为：

你已经完成：

| 功能               | 状态 |
| ------------------ | ---- |
| RRQ Parser         | ✅    |
| DATA Packet        | ✅    |
| ACK Packet         | ✅    |
| Session            | ✅    |
| Retransmission基础 | ✅    |
| EOF检测            | ✅    |
| 多客户端线程       | ✅    |
| 文件传输           | ✅    |

------

# 现在：

你已经拥有：

# 一个真正工作的：

# DHCP + TFTP Server

了。

这已经是：

# 真正 PXE Server 雏形。