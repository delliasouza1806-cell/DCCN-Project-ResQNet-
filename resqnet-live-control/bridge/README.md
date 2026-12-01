# Packet Tracer IPC Bridge Notes

Cisco Packet Tracer 9.x listens for PTMP (Packet Tracer Messaging Protocol)
connections on **TCP port 39000** (`127.0.0.1:39000`).

- **No `.pta` ExApp import is required** to connect externally over TCP.
  (Packet Tracer `.pta` meta files are binary/encrypted packages used only when
  launching an ExApp inside Packet Tracer's GUI.)
- To enable external connections in Packet Tracer:
  1. Open **Extensions → IPC → Options...**
  2. Ensure IPC is listening on port **39000** and external connections are allowed.
  3. In **ResQNet Live Control Centre → Settings**, click **Connect to Packet Tracer**.

