import struct


class DHCPOption:

    code = None

    def encode(self):
        raise NotImplementedError()


    @classmethod
    def decode(cls, data):
        raise NotImplementedError()


class MessageTypeOption(DHCPOption):

    code = 53

    def __init__(self, msg_type):
        self.msg_type = msg_type

    def encode(self):
        return struct.pack(
            "!BBB",
            self.code,
            1,
            self.msg_type
        )

    @classmethod
    def decode(cls, data):

        return cls(data[0])