"""Save a NAS login in the Windows credential store (Credential Manager).

This is what File Explorer does when "Remember my credentials" is ticked: Windows then
uses the login for every connection to that server, from Explorer and from this app.
The password goes straight to Windows through CredWriteW; it is not written to a file,
a command line or the log.
"""

from __future__ import annotations

import ctypes
import os
from ctypes import wintypes

CRED_TYPE_DOMAIN_PASSWORD = 2
CRED_PERSIST_LOCAL_MACHINE = 2  # kept after signing out, for this Windows user only


class CREDENTIALW(ctypes.Structure):
    _fields_ = [
        ("Flags", wintypes.DWORD),
        ("Type", wintypes.DWORD),
        ("TargetName", wintypes.LPWSTR),
        ("Comment", wintypes.LPWSTR),
        ("LastWritten", wintypes.FILETIME),
        ("CredentialBlobSize", wintypes.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
        ("Persist", wintypes.DWORD),
        ("AttributeCount", wintypes.DWORD),
        ("Attributes", ctypes.c_void_p),
        ("TargetAlias", wintypes.LPWSTR),
        ("UserName", wintypes.LPWSTR),
    ]


def available() -> bool:
    return os.name == "nt"


def save_server_login(server: str, username: str, password: str) -> None:
    """Remember `username`/`password` for SMB connections to `server` (name or IP)."""
    if not available():
        raise OSError("The Windows credential store is only available on Windows.")
    blob = password.encode("utf-16-le")
    buffer = (ctypes.c_ubyte * max(len(blob), 1)).from_buffer_copy(blob or b"\0")
    cred = CREDENTIALW(
        Type=CRED_TYPE_DOMAIN_PASSWORD,
        TargetName=server,
        CredentialBlobSize=len(blob),
        CredentialBlob=ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte)),
        Persist=CRED_PERSIST_LOCAL_MACHINE,
        UserName=username,
    )
    advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
    advapi32.CredWriteW.argtypes = [ctypes.POINTER(CREDENTIALW), wintypes.DWORD]
    advapi32.CredWriteW.restype = wintypes.BOOL
    if not advapi32.CredWriteW(ctypes.byref(cred), 0):
        raise ctypes.WinError(ctypes.get_last_error())
