"""The MT-32 as separate parts with their motions, after the exploded view of Roland's service notes. The leads at the rear stay where they are."""

import geo
import openable as op
from machines import mt32 as machine
from machines import mt32_board as bd
from machines import mt32_case as case
from machines import mt32_inside as mi
from machines import mt32_layout as lay
from machines import place
from machines.mt32_inart import open_art
from machines.vt100_open import share, take

STEPS = (
    "Lift off the top cover",
    "Draw the front panel forward",
    "Take the front panel apart",
    "Pull off the power key and take out the two screws at the MIDI sockets",
    "Take out the board's seven screws",
    "Ease the main board forward, out of the rear wall, and lift it",
    "Lift the main chips off the board",
)
RISE, CHIPS = 92, 46


def open_kit(a, arts):
    shut = machine.build(a, arts)
    shut["groups"]["lcd"] = [shut.pop("glass")]
    closed = op.closed(shut, "synth", "lcd", "speakers")
    m = machine.materials(a) | mi.metals(a)
    body, lcd = closed["synth"], closed["lcd"]
    case_parts = {
        "cover": take(body, "cover", "cover_mitre"), "front": take(body, "front", "d_part", "d_dots", *(o.name.split(".")[0] for o in list(body) if o.name.startswith("d_f_") and "MIDI" not in o.name)),
        "window": take(body, "window", "d_roland", "d_module", "d_mt32", "d_f_MIDI_MESSAGE"), "led": take(body, "led"), "knob": take(body, "knob"),
        "buttons": take(body, *(f"cap_{n}" for n, *_ in lay.BUTTONS)), "key": take(body, "key"), "screws": take(body, "screw", "d_cross"),
        "sockets": take(body, "din", "din_face", "nut", "bore", "dcjack", "dcpin"),
    }  # fmt: skip
    take(body, "key_well")
    chip = {
        n: mi.chips(arts, r).make(f"bits_{n}", m["bits"])
        for n, r in (("rom", "rom"), ("wave", "wave"), ("ram", "ram"), ("dac", "dac"))
    }
    chip |= {"la32": mi.la32(arts).make("bits_la32", m["bits"]), "cpu": mi.cpu(arts).make("bits_cpu", m["bits"]),
             "reverb": mi.qfp(arts, "IC17").make("bits_reverb", m["bits"]), "gate": mi.qfp(arts, "IC35").make("bits_gate", m["bits"])}  # fmt: skip
    new = {"chassis": mi.chassis(m, arts), "board": [mi.mainboard(m, arts)], "screws": [mi.screw_set(m, arts)], "regulator": [mi.regulator(m, arts)],
           "switches": [mi.switchboard(m, arts), mi.shaft(m, arts)], "display": [mi.display(m, arts)]}  # fmt: skip
    mine = [o for v in new.values() for o in v] + list(chip.values())
    place(mine, lay.UNIT_AT)
    x0, x1, s0, s1 = lay.LCD
    front = case_parts["front"][0]
    hole = case.slab("c", (x0 + x1) / 2, (s0 + s1) / 2, 74.5, 14.5, ((0, -6), (0, 0.06)), None, 1.0, 2, True)
    led = case.slab("c", lay.LED[0], lay.LED[1], 5.2, 2.8, ((0, -6), (0, 0.06)), None, 0.3, 2, True)
    shaft = case.round_out("c", *lay.KNOB, ((4.2, -6), (4.2, -1)), None, 20, True)
    place([hole, led, shaft], lay.UNIT_AT)
    geo.cut(front, [hole, led, shaft])
    lip = geo.box(
        "lip", (2 * (lay.HW - 4), 15, 1), (0, -99.5, 6.5), m["dark"], 0.2, 1
    )  # the panel's lower edge, screwed under the chassis
    place([lip], lay.UNIT_AT)
    case_parts["front"].append(lip)
    whole = [*body, *(o for v in case_parts.values() for o in v)]
    share(whole, mine)

    P, mv = op.Part, op.move

    def out(d):
        return (0, lay.OUT[0] * d, lay.OUT[1] * d)

    def at(p):
        return tuple(q + r for q, r in zip(p, lay.UNIT_AT, strict=True))

    def end(node, p, way, spread):
        return op.end(node, at(p), way, spread)

    away = [mv(3, out(-27), (0, 0.35)), mv(3, (0, 0, 78), (0.35, 1))]
    up = [mv(7, (0, 0, CHIPS))]
    parts = [
        P("chassis", "Bottom chassis", [*body, *new["chassis"]], ao=(1024, 1024), note="Steel, grey-green inside. Seven posts carry the main board. The case is screwed together from below."),
        P("panel_top", "Top cover", case_parts["cover"], [mv(1, (0, 24, 0), (0, 0.2)), mv(1, (0, 0, 75), (0.2, 0.42)), mv(1, (345, 0, 0), (0.42, 0.78)), mv(1, (0, 0, -79.8), (0.78, 1))], ao=(1024, 1024),
          note="One folded sheet of steel: top, sides and the narrow edge round the rear."),
        P("panel_front", "Front panel", case_parts["front"], [mv(2, (0, -120, 6)), mv(3, (0, 0, -12), (0.6, 1))], ao=(1024, 1024), note="Moulded plastic. It leans back so that the display can be read from above."),
        P("window", "Display window", case_parts["window"], [mv(3, out(46), (0.2, 1))], "panel_front", note="Smoked plastic, held by double-sided tape. The lettering is printed on it."),
        P("buttons", "Buttons", case_parts["buttons"], [mv(3, out(22), (0.2, 1))], "panel_front", note="Five parts and rhythm on the left, sound and volume on the right."),
        P("knob", "Select/Volume knob", case_parts["knob"], [mv(3, out(48), (0, 0.8))], "panel_front", note="It picks a sound or sets a level, depending on the button pressed last."),
        P("lcd_unit", "Display unit", new["display"], away, "panel_front", note="One line of 20 characters."),
        P("lcd", "Display", lcd, [], "lcd_unit", note="It shows the parts that play and the volume, or a message sent over MIDI."),
        P("sw_board", "Switch board", [*new["switches"], *case_parts["led"]], away, "panel_front", ao=(512, 512), note="Carries the ten key switches, the MIDI MESSAGE lamp and the volume control."),
        P("speakers", "Speakers", closed["speakers"], ao=(1024, 1024), note="Two Fostex 6301 monitors, each with an amplifier of its own inside."),
        P("power_key", "Power key", case_parts["key"], [mv(4, (0, 42, 0))], note="It sits on the switch at the edge of the main board and has to come off first."),
        P("screws_midi", "Screws at the MIDI sockets", case_parts["screws"], [mv(4, (0, 52, 0))], note="They hold the three MIDI sockets to the rear wall."),
        P("screws_board", "Board screws", new["screws"], [mv(5, (0, 0, RISE + CHIPS + 44))], note="Seven of them, on bare copper, so that they ground the board."),
        P("mainboard", "Main board", [*new["board"], *case_parts["sockets"]], [mv(6, (0, -18, 0), (0, 0.25)), mv(6, (0, 0, RISE), (0.25, 1))], ao=(2048, 2048), mates=("ic_cpu", "ic_la32", "ic_rom", "ic_wave", "ic_ram", "ic_dac", "ic_reverb", "ic_gate"),
          note="Revision 0, number 79377310 00. The sockets and the power switch sit on its rear edge. There is no mains supply inside: the adaptor gives 9 volts."),
        P("regulator", "Voltage regulator", new["regulator"], [mv(5, (-3.0, 0, 0), (0, 0.3)), mv(5, (0, 0, 46), (0.3, 1)), mv(6, (0, 0, 66), (0, 0.7))], note="Makes 5 volts for the chips. The chassis wall is its heat sink."),
        P("ic_la32", "LA32 synthesizer chip", [chip["la32"]], up, "mainboard", note="Roland's own chip. It makes up to 32 partials at a time, each a synthesized wave or a sample."),
        P("ic_cpu", "Intel 8095 processor", [chip["cpu"]], up, "mainboard", note="Reads the MIDI messages and runs the other chips. Early boards have this ceramic version."),
        P("ic_rom", "Control ROMs", [chip["rom"]], up, "mainboard", note="Program and factory sounds. The red dots on the labels give the version."),
        P("ic_wave", "Sample ROMs", [chip["wave"]], up, "mainboard", note="Two chips with the recorded attacks and the percussion."),
        P("ic_ram", "Memory", [chip["ram"]], up, "mainboard", note="Four chips of 8 KB. They forget everything when the power goes off."),
        P("ic_dac", "Digital to analogue converter", [chip["dac"]], up, "mainboard", note="A Burr-Brown PCM54, shared by all the voices."),
        P("ic_reverb", "Reverb chip", [chip["reverb"]], up, "mainboard", note="Marked Boss, Roland's brand for effects."),
        P("ic_gate", "Gate array", [chip["gate"]], up, "mainboard", note="Ties the processor to the memories, the buttons and the display."),
    ]  # fmt: skip

    def cn(name, dy=0.0, h=7.0):
        x, y, *_ = bd.PLUGS[name]
        return bd.spot(x, y + dy, h)

    grey = {"wires": ["#86888a"] * 6, "r": 0.5, "flat": True, "reach": [34, 24]}
    slant = (0, 0.4636, 0.886)
    back = tuple(-q for q in out(1))
    tail = case.face(-128.4, 22, -9.2)
    sw = case.face(100.0, 8.0, -9.8)
    led_at, light = case.face(-32.0, 34.0, -9.8), case.face(-46.0, 30.0, -9.2)
    x, y, *_ = bd.CN5
    cables = [
        {**grey, "a": end("mainboard", cn("CN1"), (0, 0, 1), (2.2, 0, 0)), "b": end("lcd_unit", tail, back, slant)},
        {**grey, "a": end("mainboard", cn("CN2"), (0, 0, 1), (2.2, 0, 0)), "b": end("lcd_unit", case.face(-124.0, 22, -9.2), back, slant)},
        {"wires": ["#b0302a", "#1d1d1f"], "r": 0.6, "a": end("mainboard", cn("CN3", 0, 5.6), (0, 0, 1), (2.4, 0, 0)), "b": end("lcd_unit", light, back, (2.0, 0, 0))},
        {"wires": ["#d8d0c0", "#1d1d1f", "#b0302a"], "r": 0.6, "a": end("mainboard", cn("CN4"), (0, 0, 1), (2.5, 0, 0)), "b": end("sw_board", led_at, back, (2.0, 0, 0))},
        {"wires": ["#b0302a", "#d8d4cc", "#c8b040", "#4a6ea0", "#d8d4cc", "#b0302a", "#d8d4cc", "#c8b040", "#4a6ea0", "#b0302a"], "r": 0.55,
         "a": end("mainboard", bd.spot(x - 0.5, y, 9), (0, 0, 1), (0, 2.5, 0)), "b": end("sw_board", sw, back, (1.4, 0, 0))},
        {"wires": ["#b0302a", "#4a6ea0", "#d8d4cc"], "r": 0.6, "a": end("mainboard", bd.spot(235.5, 34, 3), (0, 0, 1), (0, 2.0, 0)), "b": end("regulator", (mi.INNER - 3.4, -16.0, 9.6), (0, 1, 0), (1.6, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["synth", "lcd", "speakers"], "at": (0, 0, 0), "cables": cables}


__all__ = ["open_art", "open_kit"]
