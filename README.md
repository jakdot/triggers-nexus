# triggers-nexus
Python code to send triggers to the fEMG signal in Nexus.

There are two versions:

- nexus\_trigger.py: uses threading
- nexus\_trigger\_asyn.py: uses asyncio

My understanding: Both versions are ok for this task. This use case is quite lightweight, so it should not matter. Timing is important for us, so benchamrking can help decide. On my own computer, there is hardly any difference between the two use cases.
