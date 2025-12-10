"""
Trigger class for NeXus.

Uses asyncio for dealing with concurrency.

To make this work, in the Port Setup settings of BioTrace+, ensure:

    - COM3 is selected

    - Mode is something like “Serial Marker Input”, “Trigger Input”, or similar

    - Matching serial settings: rate 115200, parity None, data bits 8, stop bits 1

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

import asyncio
import serial
import serial_asyncio

class NexusTriggerAsync:
    """
    Asyncio-based high-precision trigger sender for Nexus-10 / BioTrace+.
    Uses serial_asyncio for non-blocking communication.
    """

    def __init__(
        self,
        port: str,
        baudrate: int = 115200,
        bytesize: int = serial.EIGHTBITS,
        parity: str = serial.PARITY_NONE,
        stopbits: int = serial.STOPBITS_ONE,
    ):
        self.port = port
        self.baudrate = baudrate
        self.bytesize = bytesize
        self.parity = parity
        self.stopbits = stopbits
        self.transport = None

        # Pre-build bytes for all valid trigger codes 1–255
        self.prebuilt = {i: bytes([i]) for i in range(1, 256)}

    async def __aenter__(self):
        loop = asyncio.get_running_loop()

        # serial_asyncio returns (transport, protocol)
        self.transport, _ = await serial_asyncio.create_serial_connection(
            loop,
            lambda: asyncio.Protocol(),
            self.port,
            baudrate=self.baudrate,
            bytesize=self.bytesize,
            parity=self.parity,
            stopbits=self.stopbits
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    async def send(self, code: int):
        """
        Non-blocking async trigger send.
        """
        if not (1 <= code <= 255):
            raise ValueError("Trigger code must be between 1 and 255.")

        self.transport.write(self.prebuilt[code])

        # Yield control so the event loop pushes the write immediately
        await asyncio.sleep(0)

    def close(self):
        if self.transport:
            self.transport.close()
            self.transport = None

# -----------------------------------------------------------
# Example usage cases — will run if this script is executed
# -----------------------------------------------------------

async def main():
    print("Opening NexusTriggerAsync on COM3...")

    async with NexusTriggerAsync("/dev/ttyUSB0") as trig:# COM3 in Windows
        print("Sending trigger 10 after 3000 ms...")
        await asyncio.sleep(3)
        await trig.send(10)

        print("Sending trigger 42 after 3000 ms...")
        await asyncio.sleep(3)
        await trig.send(42)

        print("Sending trigger 255 after 3000 ms...")
        await asyncio.sleep(3)
        await trig.send(255)

        # Demonstration: scheduled trigger after 300 ms
        print("Scheduling trigger 7 after 3000 ms...")
        await asyncio.sleep(3)
        await trig.send(7)

        # Demonstration: periodic triggers (every 50 ms for 500 ms)
        print("Sending periodic trigger (code=5 every 50ms for 0.5s)...")
        end_time = asyncio.get_running_loop().time() + 0.5
        while asyncio.get_running_loop().time() < end_time:
            await trig.send(5)
            await asyncio.sleep(0.050)

    print("Done. Port closed.")


# Run main when script called directly
if __name__ == "__main__":
    asyncio.run(main())
