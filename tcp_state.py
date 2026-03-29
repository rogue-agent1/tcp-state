#!/usr/bin/env python3
"""TCP state machine simulator with connection lifecycle."""
import sys

STATES = ["CLOSED","LISTEN","SYN_SENT","SYN_RCVD","ESTABLISHED","FIN_WAIT_1","FIN_WAIT_2","CLOSE_WAIT","CLOSING","LAST_ACK","TIME_WAIT"]
TRANSITIONS = {
    ("CLOSED","passive_open"):"LISTEN", ("CLOSED","active_open"):"SYN_SENT",
    ("LISTEN","syn_rcvd"):"SYN_RCVD", ("LISTEN","close"):"CLOSED",
    ("SYN_SENT","syn_ack_rcvd"):"ESTABLISHED", ("SYN_SENT","close"):"CLOSED",
    ("SYN_RCVD","ack_rcvd"):"ESTABLISHED", ("SYN_RCVD","close"):"FIN_WAIT_1",
    ("ESTABLISHED","close"):"FIN_WAIT_1", ("ESTABLISHED","fin_rcvd"):"CLOSE_WAIT",
    ("FIN_WAIT_1","ack_rcvd"):"FIN_WAIT_2", ("FIN_WAIT_1","fin_rcvd"):"CLOSING",
    ("FIN_WAIT_2","fin_rcvd"):"TIME_WAIT",
    ("CLOSE_WAIT","close"):"LAST_ACK", ("CLOSING","ack_rcvd"):"TIME_WAIT",
    ("LAST_ACK","ack_rcvd"):"CLOSED", ("TIME_WAIT","timeout"):"CLOSED",
}

class TCPConn:
    def __init__(self): self.state, self.history = "CLOSED", ["CLOSED"]
    def event(self, ev):
        key = (self.state, ev)
        if key in TRANSITIONS:
            self.state = TRANSITIONS[key]; self.history.append(self.state); return True
        return False

def main():
    if len(sys.argv) < 2: print("Usage: tcp_state.py <demo|test>"); return
    if sys.argv[1] == "test":
        c = TCPConn()
        assert c.event("active_open"); assert c.state == "SYN_SENT"
        assert c.event("syn_ack_rcvd"); assert c.state == "ESTABLISHED"
        assert c.event("close"); assert c.state == "FIN_WAIT_1"
        assert c.event("ack_rcvd"); assert c.state == "FIN_WAIT_2"
        assert c.event("fin_rcvd"); assert c.state == "TIME_WAIT"
        assert c.event("timeout"); assert c.state == "CLOSED"
        s = TCPConn(); s.event("passive_open"); assert s.state == "LISTEN"
        s.event("syn_rcvd"); s.event("ack_rcvd"); assert s.state == "ESTABLISHED"
        s.event("fin_rcvd"); assert s.state == "CLOSE_WAIT"
        s.event("close"); assert s.state == "LAST_ACK"
        assert not TCPConn().event("fin_rcvd")  # invalid from CLOSED
        print("All tests passed!")
    else:
        c = TCPConn()
        for ev in ["active_open","syn_ack_rcvd","close","ack_rcvd","fin_rcvd","timeout"]:
            c.event(ev); print(f"  {ev} -> {c.state}")

if __name__ == "__main__": main()
