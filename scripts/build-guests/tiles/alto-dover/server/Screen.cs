using Contralto.Display;

namespace DoverServer;

/// <summary>The Alto's screen, kept only as bits. Once a field the machine may be told to wait.</summary>
sealed class Screen : IAltoDisplay
{
    const int Words = 38, Lines = 808;
    readonly ushort[] _words = new ushort[Words * Lines];

    /// <summary>Called on the machine's own thread at the end of each field, 60 times a second of its time.</summary>
    public Action? Field;

    public void DrawDisplayWord(int scanline, int wordOffset, ushort dataWord, bool lowRes)
    {
        if (scanline < 0 || scanline >= Lines) return;
        if (!lowRes)
        {
            Put(scanline, wordOffset, dataWord);
            return;
        }
        uint wide = 0;
        for (int i = 15; i >= 0; i--) wide = (wide << 2) | (((dataWord >> i) & 1) != 0 ? 3u : 0u);
        Put(scanline, wordOffset * 2, (ushort)(wide >> 16));
        Put(scanline, wordOffset * 2 + 1, (ushort)wide);
    }

    void Put(int line, int word, ushort value)
    {
        if (word >= 0 && word < Words) _words[line * Words + word] = value;
    }

    public void DrawCursorWord(int scanline, int xOffset, bool whiteOnBlack, ushort cursorWord) { }

    public void Render() => Field?.Invoke();

    public byte[] Picture()
    {
        var grey = new byte[Words * 16 * Lines];
        for (int i = 0; i < grey.Length; i++)
            grey[i] = (_words[i / 16] >> (15 - i % 16) & 1) != 0 ? (byte)0 : (byte)255;
        return Png.Encode(grey, Words * 16, Lines);
    }
}
