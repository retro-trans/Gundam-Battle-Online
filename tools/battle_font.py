"""Proportional ASCII metrics for the two proportional RM04 game fonts."""
import hashlib
import struct

from disc import SOURCE


def metrics(size):
    # JIS row 29h is the single-byte Latin set. Four 2-bit pixels per byte.
    font = (SOURCE / 'disc' / f'S{size}RM04.FON').read_bytes()
    stride = 16 + 5 * size
    widths = bytearray([6])
    for ch in range(33, 127):
        row, col = (0x2c, 0x23) if ch == 126 else (0x29, ch)
        pos = ((row-33)*94 + col-33)*stride
        if font[pos:pos+2] != bytes((col, row)):
            raise ValueError(f'Unexpected RM04 record {size}/{ch}')
        ink = [i%5*4 + x + 1
               for i, byte in enumerate(font[pos+16:pos+stride])
               for x in range(4) if byte >> (6-2*x) & 3]
        # Most glyphs already have one blank pixel on the left.
        widths.append(max(ink, default=size//2))
    return widths


def check(data, start, end, digest):
    if hashlib.sha256(data[start:end]).hexdigest() != digest:
        raise ValueError(f'Unexpected font code at {start:x}')


def menu_metrics(data):
    check(data, 0x3c0a, 0x3eb8, '90a2d93b80c681441b8511b93c8c01b586355c94895f46c2501c44bfab2481c8')
    # Replace ASCII comparisons inside the mode 1/2 branch. Preserve the
    # halfwidth kana cases at 3c8c and 3ce2, including their literal pool.
    struct.pack_into('<H', data, 0x3c2e, 0xa047)  # space -> 3cc0
    struct.pack_into('<15H', data, 0x3ca2,
        0xc880, 0x8b1d,  # tst #128,r0 / bf 3ce2
        0x70e0, 0xe15e, 0x3016, 0x8910,  # unsigned index >94 -> 3cd0
        0x6103, 0x6063, 0x8801, 0xc718,  # index -> r1, mode 1, mova 3d18
        0x8901, 0xc734, 0x70fe,  # else mova 3d8c - 2
        0x000b, 0x001c)  # rts / mov.b @(r0,r1),r0
    struct.pack_into('<12H', data, 0x3cc0,
        0x6063, 0x8801, 0x8901, 0x8802, 0x8b04,
        0xafea, 0xe020, 0x0009, 0xa0a0, 0x0009, 0xa08f, 0x0009)
    struct.pack_into('<HH', data, 0x3d14, 0xa081, 0x0009)  # other kana -> 3e1a
    for pos, size in ((0x3d18,18), (0x3d8a,20)):
        data[pos:pos+95] = metrics(size)


def alert_metrics(data):
    check(data, 0x1ee14, 0x1ee34, 'bbe13b17778de7c843d02a9b041f6add58976b8b8647517cde429d6c91adb342')
    check(data, 0x1efbe, 0x1efec, 'a8f38b71536c7e581cdb17165262e3a9322a1df94bf6ca2eda0f59aaf8ecfb4c')
    # r8 still points to the current glyph ID. Cache pixels in the preceding
    # word for singles, retaining 2 for double-byte and r12 for parser length.
    struct.pack_into('<18H', data, 0x1efbe,
        0x2801, 0x60c3, 0x8802, 0x8903,
        0xd307, 0x430b, 0x64d0, 0x0009,  # width(*r13)
        0x78fe, 0x2801, 0xf38d, 0xe008, 0xf837,  # reset fade
        0x61e3, 0x7104, 0xa006, 0x0009, 0x0009  # restore color record base r14+4
    )
    struct.pack_into('<I', data, 0x1efe4, 0x8c013c0a)
    # Both the sampled texture width and the cursor use this same float.
    struct.pack_into('<8H', data, 0x1ee24,
        0x405a, 0xf32d, 0x8802, 0x8f01, 0xe020, 0xf3cc, 0xff37, 0x0009)
