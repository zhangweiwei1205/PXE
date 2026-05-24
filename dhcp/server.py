import socket

from utils.base_server import BaseServer

from dhcp.packet import DHCPPacket


class DHCPServer(BaseServer):

    def __init__(self, config, logger):

        super().__init__()

        self.config = config

        self.logger = logger

        self.sock = None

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

    def run_loop(self):

        while self.running:

            try:

                data, addr = self.sock.recvfrom(
                    4096
                )

                packet = DHCPPacket.from_bytes(
                    data
                )

                self.logger.info(
                    f"DHCP xid={packet.xid}"
                )

                self.logger.info(
                    f"Packet from {addr}"
                )

            except Exception as e:

                self.logger.exception(e)