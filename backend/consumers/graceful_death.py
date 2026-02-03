import signal

class GracefulDeath:
    """
    Catch signals to allow graceful shutdown.
    """

    def __init__(self):
        self.received_term_signal = False
        signal.signal(signal.SIGINT, self.handler)
        signal.signal(signal.SIGTERM, self.handler)

    def handler(self, signum, frame):
        print(f"Received signal {signum}")
        self.received_term_signal = True
