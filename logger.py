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