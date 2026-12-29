"""Files of an Alto file system on a Diablo 31 pack, as ContrAlto stores the pack.

altofs.py PACK           names and lengths
altofs.py PACK NAME...   the text of the files
"""

import struct
import sys

SECTOR = 534  # bytes: one filler word, two header words, eight label words, 256 data words
DATA = 22


class Pack:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.bytes = bytearray(f.read())

    def sector(self, at):
        """The label and the data of one sector. The Alto put the first character in a word's high byte."""
        words = struct.unpack_from("<267H", self.bytes, at * SECTOR)
        return words[3:11], struct.pack(">256H", *words[11:])

    def write(self, at, data):
        struct.pack_into("<256H", self.bytes, at * SECTOR + DATA, *struct.unpack(">256H", data))

    def files(self):
        """Every file: a dictionary from its page numbers to (sector, bytes used)."""
        found = {}
        for at in range(len(self.bytes) // SECTOR):
            label, _ = self.sector(at)
            if label[5] not in (0, 0xFFFF):
                found.setdefault((label[6], label[7], label[5]), {})[label[4]] = (at, label[3])
        return [pages for pages in found.values() if 0 in pages]

    def name(self, pages):
        leader = self.sector(pages[0][0])[1]
        return leader[13 : 13 + leader[12]].decode("latin1").rstrip(".")

    def text(self, pages):
        used = [pages[n] for n in sorted(pages) if n]
        return b"".join(self.sector(at)[1][:length] for at, length in used)


def main():
    pack = Pack(sys.argv[1])
    wanted = [name.lower() for name in sys.argv[2:]]
    for pages in sorted(pack.files(), key=lambda p: pack.name(p).lower()):
        name = pack.name(pages)
        if not wanted:
            print(name, len(pack.text(pages)))
        elif name.lower() in wanted:
            sys.stdout.write(pack.text(pages).decode("latin1").replace("\r", "\n") + "\n")


if __name__ == "__main__":
    main()
