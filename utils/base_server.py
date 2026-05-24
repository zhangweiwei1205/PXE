class BaseServer:

    def __init__(self):

        self.running = False

    def start(self):

        raise NotImplementedError

    def stop(self):

        self.running = False