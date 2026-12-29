using Contralto.IO.Printing;

namespace DoverServer;

/// <summary>
/// The Dover's paper: each page the laser has drawn becomes a PNG picture, and a finished job is written to
/// the output in one piece. Spruce prints the last page of a job first, and its break page, which says whose job it is, at the very end.
/// </summary>
sealed class Pages : IPageSink
{
    // 384 lines to the inch, a sheet of 8 1/2 by 11 inches; a dot of the picture is two by two of the laser's.
    const int Wide = 1632, High = 2112, MostPages = 21, MostBytes = 3900000;
    readonly string _to;
    readonly List<byte[]> _pages = new();

    // Where the sheet lies under the laser: found from Bravo's margins and the bars of Spruce's break page.
    const int ShiftX = 84, ShiftY = -144;

    /// <summary>Told when a job has been handed over.</summary>
    public static Action? Done;

    public Pages(string to) { _to = to; }

    public void StartDoc() { _pages.Clear(); }

    /// <summary>The laser goes along the long side of the sheet, and the sheet moves the short way.</summary>
    public void AddPage(byte[] raster, int width, int height)
    {
        if (_pages.Count == MostPages) return;
        int stride = height / 8;
        var grey = new byte[Wide * High];
        for (int y = 0; y < High; y++)
            for (int x = 0; x < Wide; x++)
            {
                int dark = 0;
                for (int i = 0; i < 2; i++)
                    for (int j = 0; j < 2; j++)
                    {
                        int line = x * 2 + i + ShiftX, dot = height - 1 - (y * 2 + j + ShiftY);
                        if (line < 0 || line >= width || dot < 0 || dot >= height) continue;
                        if ((raster[line * stride + dot / 8] >> (7 - dot % 8) & 1) == 0) dark++;
                    }
                grey[y * Wide + x] = (byte)(255 - dark * 255 / 4);
            }
        _pages.Add(Png.Encode(grey, Wide, High));
        Console.WriteLine($"page {_pages.Count}: {width} lines of {height} dots");
    }

    public void EndDoc()
    {
        _pages.Reverse();
        int bytes = 0;
        using var all = new MemoryStream();
        foreach (byte[] page in _pages)
        {
            if ((bytes += page.Length) > MostBytes) break;
            all.Write(page);
        }
        Console.WriteLine($"job: {_pages.Count} pages, {all.Length} bytes");
        if (Directory.Exists(_to))
            for (int i = 0; i < _pages.Count; i++)
                File.WriteAllBytes(Path.Combine(_to, $"{DateTime.Now:HHmmssfff}-{i + 1}.png"), _pages[i]);
        else
            using (var port = new FileStream(_to, FileMode.Open, FileAccess.Write))
                port.Write(all.ToArray());
        _pages.Clear();
        Done?.Invoke();
    }
}
