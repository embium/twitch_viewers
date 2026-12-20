import argparse
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from streamlink.session.session import Streamlink


class TwitchViewBot:
    def __init__(self):
        self.connected = 0
        self._connected_lock = threading.Lock()

    def play_twitch_stream(
        self,
        channel_name: str,
        quality: str = "best",
        proxy: str | None = None,
        stop_event: threading.Event | None = None,
    ):
        """Read a Twitch stream until it ends or shutdown is requested."""
        stop_event = stop_event or threading.Event()

        while not stop_event.is_set():
            session = Streamlink()
            if proxy:
                session.set_option("http-proxy", proxy)

            streams = session.streams(f"https://twitch.tv/{channel_name}")
            if not streams or quality not in streams:
                raise ValueError(f"Stream offline or quality '{quality}' unavailable.")

            fd = streams[quality].open()
            with self._connected_lock:
                self.connected += 1

            try:
                while not stop_event.is_set():
                    # Read 8KB chunks to keep the stream active.
                    data = fd.read(8192)
                    if not data:
                        break
            finally:
                fd.close()
                with self._connected_lock:
                    self.connected -= 1

            # Avoid a tight reconnect loop when the stream ends.
            stop_event.wait(5)

    def background_task(self, stop_event: threading.Event):
        while not stop_event.is_set():
            with self._connected_lock:
                connected = self.connected
            print(f"Connected: {connected}")
            stop_event.wait(1)

    def play_twitch_streams(
        self,
        channel_name: str,
        quality: str = "best",
        workers: int = 5,
        proxy: str | None = None,
    ):
        """Keep multiple viewers connected to one Twitch channel."""
        if workers < 1:
            raise ValueError("workers must be at least 1")

        stop_event = threading.Event()
        status_thread = threading.Thread(
            target=self.background_task,
            args=(stop_event,),
            name="twitch-status",
        )
        status_thread.start()

        try:
            with ThreadPoolExecutor(
                max_workers=workers,
                thread_name_prefix="twitch-stream",
            ) as executor:
                futures = {
                    executor.submit(
                        self.play_twitch_stream,
                        channel_name,
                        quality,
                        proxy,
                        stop_event,
                    )
                    for _ in range(workers)
                }

                try:
                    for future in as_completed(futures):
                        future.result()
                except BaseException:
                    stop_event.set()
                    for future in futures:
                        future.cancel()
                    raise
        finally:
            stop_event.set()
            status_thread.join()


def main():
    parser = argparse.ArgumentParser(description="Read Twitch streams concurrently")
    parser.add_argument("channel", help="Twitch channel name")
    parser.add_argument("--quality", default="best", help="Stream quality")
    parser.add_argument(
        "--workers", type=int, default=5, help="Number of worker threads"
    )
    parser.add_argument("--proxy", help="Proxy server URL")
    args = parser.parse_args()

    client = TwitchViewBot()
    client.play_twitch_streams(
        args.channel, quality=args.quality, workers=args.workers, proxy=args.proxy
    )


if __name__ == "__main__":
    main()
