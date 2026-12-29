using System.Buffers.Binary;
using System.IO.Compression;

namespace DoverServer;

/// <summary>Writes a picture of greys, 0 black to 255 white, as a PNG file.</summary>
static class Png
{
    static readonly uint[] Crc = MakeCrc();

    static uint[] MakeCrc()
    {
        var table = new uint[256];
        for (uint n = 0; n < 256; n++)
        {
            uint c = n;
            for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xedb88320 ^ (c >> 1) : c >> 1;
            table[n] = c;
        }
        return table;
    }

    static void Chunk(Stream to, string type, byte[] data)
    {
        var body = new byte[4 + data.Length];
        for (int i = 0; i < 4; i++) body[i] = (byte)type[i];
        data.CopyTo(body, 4);
        uint c = 0xffffffff;
        foreach (byte b in body) c = Crc[(c ^ b) & 0xff] ^ (c >> 8);
        Span<byte> four = stackalloc byte[4];
        BinaryPrimitives.WriteInt32BigEndian(four, data.Length);
        to.Write(four);
        to.Write(body);
        BinaryPrimitives.WriteUInt32BigEndian(four, c ^ 0xffffffff);
        to.Write(four);
    }

    public static byte[] Encode(byte[] grey, int width, int height)
    {
        using var to = new MemoryStream();
        to.Write(new byte[] { 0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a });
        var head = new byte[13];
        BinaryPrimitives.WriteInt32BigEndian(head.AsSpan(0), width);
        BinaryPrimitives.WriteInt32BigEndian(head.AsSpan(4), height);
        head[8] = 8;
        Chunk(to, "IHDR", head);
        using (var packed = new MemoryStream())
        {
            using (var z = new ZLibStream(packed, CompressionLevel.Optimal, true))
                for (int y = 0; y < height; y++)
                {
                    z.WriteByte(0);
                    z.Write(grey, y * width, width);
                }
            Chunk(to, "IDAT", packed.ToArray());
        }
        Chunk(to, "IEND", Array.Empty<byte>());
        return to.ToArray();
    }
}
