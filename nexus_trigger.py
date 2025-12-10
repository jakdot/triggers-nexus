"""

Class for Nexus triggers.

Before you use it, you have the do the following:


  1. Run this in your terminal to add yourself to the dialout group:
  sudo usermod -a -G dialout $USER
  2. Log out and log back in (or reboot)
  3. Verify you're in the group:
  groups
  3. You should see dialout in the list.
  4. Then run your script:
  python3 nexus_trigger.py

"""

import serial
import threading

class NexusTrigger:
    """
    Cross-platform trigger sender for Nexus-10 / BioTrace+ or any serial trigger device.
    Implemented as a context manager for automatic setup/cleanup.
    """

    def __init__(
        self,
        port: str,
        baudrate: int = 115200,
        bytesize: int = serial.EIGHTBITS,
        parity: str = serial.PARITY_NONE,
        stopbits: int = serial.STOPBITS_ONE,
        timeout: float = 0
    ):
        self.port = port
        self.baudrate = baudrate
        self.bytesize = bytesize
        self.parity = parity
        self.stopbits = stopbits
        self.timeout = timeout

        self.ser = None
        self.lock = threading.Lock()

    def __enter__(self):
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=self.bytesize,
                parity=self.parity,
                stopbits=self.stopbits,
                timeout=self.timeout,
                write_timeout=0
            )
        except Exception as e:
            raise RuntimeError(f"Could not open serial port {self.port}: {e}")

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        # Do not suppress exceptions → return False
        return False

    def send(self, code: int):
        """
        Send a single trigger code (1–255).
        """
        if not (1 <= code <= 255):
            raise ValueError("Trigger code must be in range 1–255.")

        data = bytes([code])

        with self.lock:
            self.ser.write(data)
            self.ser.flush()   # ensures immediate transmission

    def close(self):
        with self.lock:
            if self.ser and self.ser.is_open:
                self.ser.close()

if __name__ == "__main__":

    import time

    with NexusTrigger("/dev/ttyUSB0") as trig: # COM3 in Windows
        trig.send(10)
        time.sleep(1)
        trig.send(42)
        time.sleep(1)
        trig.send(255)
