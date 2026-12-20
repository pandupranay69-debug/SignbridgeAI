import pyttsx3
import threading
import queue


class SpeechOutput:

    def __init__(self):
        self.speech_queue = queue.Queue(maxsize=1)
        self.engine_error = None
        self.ready = threading.Event()

        self.worker = threading.Thread(
            target=self._speech_worker,
            daemon=True
        )
        self.worker.start()

        self.ready.wait(timeout=5)

    def _speech_worker(self):

        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 155)
            engine.setProperty("volume", 1.0)

        except Exception as error:
            self.engine_error = error
            self.ready.set()
            return

        self.ready.set()

        while True:
            text = self.speech_queue.get()

            if text is None:
                break

            try:
                engine.say(text)
                engine.runAndWait()

            except Exception as error:
                self.engine_error = error

    def speak(self, text):

        if not text or not text.strip():
            return

        if self.engine_error is not None:
            return

        try:
            self.speech_queue.put_nowait(text)

        except queue.Full:
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                pass

            try:
                self.speech_queue.put_nowait(text)
            except queue.Full:
                pass

    def stop(self):

        # Clear pending speech.
        # Currently playing speech may finish normally.
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
