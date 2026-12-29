using System.Collections.Concurrent;
using Contralto;
using Contralto.IO;

namespace DoverServer;

/// <summary>
/// An Alto without a screen: the print server of the museum's Alto, with Orbit and a Dover.
///   DoverServer serve  CONFIG OUTPUT START-SCRIPT   boot, then sleep until a packet comes for it
///   DoverServer script OUTPUT SCRIPT CONFIG...      one or more Altos, driven by a script, as fast as it goes
/// </summary>
static class Program
{
    static int Main(string[] args)
    {
        if (args.Length == 4 && args[0] == "serve") return new Server(args[1], args[2], args[3]).Run();
        if (args.Length >= 4 && args[0] == "script") return new Machines(args[1], args[3..]).Play(args[2]);
        Console.Error.WriteLine("usage: serve CONFIG OUTPUT START-SCRIPT | script OUTPUT SCRIPT CONFIG...");
        return 2;
    }
}

/// <summary>One Alto and the fingers on its keyboard.</summary>
sealed class Machine
{
    public const long Second = 5882353;   // microinstructions of 170 ns
    public readonly AltoSystem Alto;
    public readonly Screen Screen = new();

    public Machine(string config)
    {
        StartupOptions.ConfigurationFile = config;
        Alto = new AltoSystem(new Configuration(true));
        Alto.AttachDisplay(Screen);
    }

    static readonly Dictionary<char, AltoKey> Plain = new()
    {
        [' '] = AltoKey.Space, ['-'] = AltoKey.Minus, ['='] = AltoKey.Plus, [','] = AltoKey.Comma, ['.'] = AltoKey.Period,
        [';'] = AltoKey.Semicolon, ['\''] = AltoKey.Quote, ['['] = AltoKey.LBracket, [']'] = AltoKey.RBracket,
        ['/'] = AltoKey.FSlash, ['\\'] = AltoKey.BSlash,
    };
    const string Shifted = "!@#$%~&*()", Digits = "1234567890";

    public static (AltoKey, bool) KeyOf(char c)
    {
        if (char.IsLetter(c)) return (Enum.Parse<AltoKey>(char.ToUpperInvariant(c).ToString()), char.IsUpper(c));
        if (char.IsDigit(c)) return (Enum.Parse<AltoKey>("D" + c), false);
        if (Shifted.IndexOf(c) is >= 0 and var at) return (Enum.Parse<AltoKey>("D" + Digits[at]), true);
        if (Plain.TryGetValue(c, out AltoKey key)) return (key, false);
        return c switch
        {
            ':' => (AltoKey.Semicolon, true), '?' => (AltoKey.FSlash, true), '"' => (AltoKey.Quote, true),
            '+' => (AltoKey.Plus, true), '<' => (AltoKey.Comma, true), '>' => (AltoKey.Period, true),
            _ => throw new ArgumentException($"no key for {c}"),
        };
    }
}

/// <summary>Altos side by side, step by step together: what they do does not depend on the load of the host.</summary>
sealed class Machines
{
    readonly Machine[] _all;

    public Machines(string output, string[] configs)
    {
        DoverROS.PageSink = () => new Pages(output);
        _all = configs.Select(config => new Machine(config)).ToArray();
    }

    void RunFor(double seconds)
    {
        for (long n = (long)(seconds * Machine.Second); n > 0; n--)
            foreach (Machine machine in _all) machine.Alto.SingleStep();
    }

    void Press(Machine on, params AltoKey[] keys)
    {
        foreach (AltoKey key in keys) { on.Alto.Keyboard.KeyDown(key); RunFor(0.05); }
        foreach (AltoKey key in keys.Reverse()) { on.Alto.Keyboard.KeyUp(key); RunFor(0.05); }
    }

    /// <summary>Lines "[number of the machine] order words".</summary>
    public int Play(string script)
    {
        bool save = false;
        foreach (string line in script == "-" ? Lines(Console.In) : File.ReadLines(script))
        {
            string[] words = line.Split(' ');
            Machine on = _all[0];
            if (words.Length > 1 && int.TryParse(words[0], out int number)) { on = _all[number]; words = words[1..]; }
            string rest = string.Join(' ', words[1..]);
            switch (words[0])
            {
                case "": case "#": break;
                case "run": RunFor(double.Parse(rest)); break;
                case "type":
                    foreach (char c in rest)
                    {
                        (AltoKey key, bool shift) = Machine.KeyOf(c);
                        if (shift) Press(on, AltoKey.LShift, key); else Press(on, key);
                    }
                    break;
                case "key": Press(on, words[1..].Select(w => Enum.Parse<AltoKey>(w, true)).ToArray()); break;
                case "point": on.Alto.MouseAndKeyset.MouseMoveAbsolute(int.Parse(words[1]), int.Parse(words[2])); RunFor(0.3); break;
                case "click":
                    AltoMouseButton button = Enum.Parse<AltoMouseButton>(rest, true);
                    on.Alto.MouseAndKeyset.MouseDown(button); RunFor(0.4); on.Alto.MouseAndKeyset.MouseUp(button); RunFor(0.2); break;
                case "shot": File.WriteAllBytes(rest, on.Screen.Picture()); break;
                case "save": save = true; break;
                default: Console.Error.WriteLine($"no order {line}"); return 1;
            }
        }
        foreach (Machine machine in _all) machine.Alto.Shutdown(save);
        return 0;
    }

    static IEnumerable<string> Lines(TextReader from) { while (from.ReadLine() is string line) yield return line; }
}

/// <summary>
/// The server. It runs as fast as the host lets it, but only while it has something to do: after a minute and a half of its
/// own time without a packet for it, or ten seconds after a job, it stands still and costs nothing.
/// </summary>
sealed class Server
{
    const int IdleFields = 60 * 90, AfterJob = 60 * 10;
    readonly Machine _machine;
    readonly string _script;
    readonly AutoResetEvent _packet = new(false);
    int _quiet;
    bool _started;

    public Server(string config, string output, string script)
    {
        DoverROS.PageSink = () => new Pages(output);
        _script = script;
        _machine = new Machine(config);
    }

    public int Run()
    {
        byte me = _machine.Alto.Configuration.HostAddress;
        UDPEncapsulation.Received = data =>
        {
            // Length, then who it is for. What is sent to everybody does not wake it.
            if (data.Length > 3 && data[2] == me) { Volatile.Write(ref _quiet, 0); _packet.Set(); }
        };
        Pages.Done = () => Volatile.Write(ref _quiet, IdleFields - AfterJob);
        _machine.Screen.Field = Field;
        IEnumerator<string> script = File.ReadLines(_script).GetEnumerator();
        long next = 0, at = 0;
        Queue<Action> keys = new();
        while (true)
        {
            if (at++ >= next)
            {
                if (keys.TryDequeue(out Action? act)) { act(); next = at + Machine.Second / 20; }
                else if (script.MoveNext()) next = at + Order(script.Current, keys);
                else { next = long.MaxValue; _started = true; Console.WriteLine("ready"); }
            }
            _machine.Alto.SingleStep();
        }
    }

    long Order(string line, Queue<Action> keys)
    {
        string[] words = line.Split(' ', 2);
        if (words[0] == "run") return (long)(double.Parse(words[1]) * Machine.Second);
        if (words[0] == "line")
        {
            foreach (char c in words[1])
            {
                (AltoKey key, bool shift) = Machine.KeyOf(c);
                if (shift) keys.Enqueue(() => _machine.Alto.Keyboard.KeyDown(AltoKey.LShift));
                keys.Enqueue(() => _machine.Alto.Keyboard.KeyDown(key));
                keys.Enqueue(() => _machine.Alto.Keyboard.KeyUp(key));
                if (shift) keys.Enqueue(() => _machine.Alto.Keyboard.KeyUp(AltoKey.LShift));
            }
            keys.Enqueue(() => _machine.Alto.Keyboard.KeyDown(AltoKey.Return));
            keys.Enqueue(() => _machine.Alto.Keyboard.KeyUp(AltoKey.Return));
        }
        return 0;
    }

    void Field()
    {
        if (!_started || Interlocked.Increment(ref _quiet) < IdleFields) return;
        Console.WriteLine("asleep");
        // The bell may still ring for a packet that has been dealt with: only a new one ends the quiet.
        while (Volatile.Read(ref _quiet) >= IdleFields) _packet.WaitOne();
        Console.WriteLine("awake");
    }
}
