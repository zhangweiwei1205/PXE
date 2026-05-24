from dataclasses import dataclass


@dataclass
class Config:

    # DHCP
    dhcp_bind_ip: str = "0.0.0.0"

    dhcp_port: int = 67

    server_ip: str = "192.168.1.10"

    subnet_mask: str = "255.255.255.0"

    router: str = "192.168.1.10"

    dns: str = "8.8.8.8"

    lease_time: int = 3600

    ip_pool_start: str = "192.168.1.100"

    ip_pool_size: int = 50

    # TFTP
    tftp_bind_ip: str = "0.0.0.0"

    tftp_port: int = 69

    tftp_root: str = "./boot"