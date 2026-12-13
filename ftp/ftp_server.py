#!/usr/bin/env python3
"""EagleEye FTP server (pyftpdlib). Install: pip3 install --break-system-packages pyftpdlib"""
from pyftpdlib.authorizers import DummyAuthorizer
from pyftpdlib.handlers import FTPHandler
from pyftpdlib.servers import FTPServer
import os

STORAGE = "/srv/ftp"          # change to your folder or mounted USB (e.g. /media/usb)
USER, PASS, PORT = "aariful", "Aariful2026", 21   # change the password!

os.makedirs(STORAGE, exist_ok=True)
auth = DummyAuthorizer()
# perm: full read + write (list, retr, stor, delete, rename, mkdir, etc.)
auth.add_user(USER, PASS, STORAGE, perm="elradfmwMT")
handler = FTPHandler
handler.authorizer = auth
handler.banner = "EagleEye FTP server ready."
handler.passive_ports = range(60000, 60050)
server = FTPServer(("0.0.0.0", PORT), handler)
server.max_cons = 256
server.max_cons_per_ip = 20
print("FTP serving %s on port %d as user %s" % (STORAGE, PORT, USER))
server.serve_forever()
