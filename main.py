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