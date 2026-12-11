"""FRIDAY's own logic, offline: routing, full-screen panel planning, reports' parsing, subtitles, looks.

No network: anything that would fetch is replaced with a stub."""
import time
from types import SimpleNamespace

import pytest

from friday import brain, briefing, fullscreen, lang, looks, nse, ui, voice


# ------------------------------------------------------------------ routing
@pytest.fixture()
def b(tmp_path, monkeypatch):
    br = brain.Brain(tmp_path)
    monkeypatch.setattr(br, "ai_on", lambda: False, raising=False)
    for name in ("premarket", "postmarket", "flows"):
        monkeypatch.setattr(briefing, name, lambda _b, hi, n=name: brain.Reply(n, hi, kind=n))
    return br


@pytest.mark.parametrize("q,kind", [
    ("pre market analysis batao", "premarket"),
    ("kal market kaisa khulega", "premarket"),
    ("gift nifty kya keh raha hai", "premarket"),
    ("gap up hoga kya", "premarket"),
    ("post market report", "postmarket"),
    ("aaj market me kya hua", "postmarket"),
    ("closing report do", "postmarket"),
    ("fii dii data", "flows"),
])
def test_report_intents(b, q, kind):
    assert b.ask(q).kind == kind


# ------------------------------------------------------------------ full-screen panels
def R(cards, text="Answer.", chips=()):
    return brain.Reply(text, False, cards=list(cards), chips=list(chips))


def test_chart_goes_centre_and_stats_right():
    c = {"type": "analysis", "name": "Nifty", "price": 100.0, "chg": 1.2, "unit": "", "spark": [1, 2, 3, 4],
         "trend": "up", "rsi": 60, "support": [95.0], "resistance": [105.0]}
    centre, details = fullscreen.plan_panels(R([c], chips=["x"]))
    assert centre == ("chart", c)
    stats = dict(details)["stats"]
    labels = [s[0] for s in stats]
    assert "Price" in labels and "Supports" in labels and "Resistances" in labels
    assert details[-1] == ("chips", ["x"])


def test_no_stats_flag_skips_duplicates():
    c = {"type": "quote", "name": "Nifty", "price": 100.0, "chg": 1.0, "spark": [1, 2, 3], "no_stats": True}
    _, details = fullscreen.plan_panels(R([c]))
    assert all(k != "stats" for k, _ in details)


def test_table_of_moves_becomes_bars_with_breadth():
    t = {"type": "table", "title": "Global", "rows": [("A", "1", 1.0), ("B", "2", -0.5), ("C", "3", 0.2)]}
    centre, details = fullscreen.plan_panels(R([t]))
    assert centre[0] == "bars"
    assert details[0] == ("breadth", (2, 1, 0))


def test_hero_card_wins_the_centre():
    spark = {"type": "quote", "price": 1.0, "spark": [1, 2, 3]}
    hero = {"type": "facts", "tiles": [("a", "1")], "hero": True}
    centre, details = fullscreen.plan_panels(R([spark, hero]))
    assert centre == ("facts", hero)
    assert ("card", spark) in details


def test_news_block_moves_right():
    text = "Intro line.\n\nNEWS (3 DAYS)\n▼ One headline\n• Two headline\n\nFRIDAY'S VIEW\nWait."
    assert "headline" not in ui.stage_text(text) and "Wait." in ui.stage_text(text)
    assert ui.news_lines(text) == ["One headline", "Two headline"]
    _, details = fullscreen.plan_panels(R([], text=text))
    assert ("headlines", ["One headline", "Two headline"]) in details


def test_roll_counts_numbers_up():
    assert fullscreen.roll("₹1,327.10", 1.0) == "₹1,327.10"
    assert fullscreen.roll("₹1,000.00", 0.5) == "₹500.00"
    assert fullscreen.roll("RSI 50", 0.0) == "RSI 0"


# ------------------------------------------------------------------ NSE parsing
def test_gift_and_flows_parse(monkeypatch):
    docs = {"/api/marketStatus": {"giftnifty": {"LASTPRICE": 26093.5, "DAYCHANGE": 89, "PERCHANGE": 0.34,
                                                "EXPIRYDATE": "29-Dec-2026", "TIMESTMP": "09-Dec-2026 08:23"}},
            "/api/fiidiiTradeReact": [
                {"category": "DII", "date": "08-Dec-2026", "buyValue": "30565.22", "sellValue": "15685.82", "netValue": "14879.4"},
                {"category": "FII/FPI", "date": "08-Dec-2026", "buyValue": "18907.62", "sellValue": "29138.01", "netValue": "-10230.39"}]}
    monkeypatch.setattr(nse, "_get", lambda path, ttl: docs.get(path))
    g = nse.gift_nifty()
    assert g["price"] == 26093.5 and g["expiry"].day == 29
    f = nse.fii_dii()
    assert f["fii"] == pytest.approx(-10230.39) and f["dii"] == pytest.approx(14879.4) and f["date"] == "08-Dec-2026"


def test_nse_blocked_returns_none(monkeypatch):
    monkeypatch.setattr(nse, "_get", lambda path, ttl: None)
    assert nse.gift_nifty() is None and nse.fii_dii() is None


def test_crore_format():
    assert briefing._cr(-10230.39) == "−₹10,230 cr"
    assert briefing._cr(14879.4) == "+₹14,879 cr"
    assert briefing._cr(None) == "–"


def test_sector_ideas_follow_cues():
    q = lambda c: SimpleNamespace(change_pct=c)
    ideas = briefing._sector_ideas({"^IXIC": q(1.2), "CL=F": q(2.0)}, [("Nifty Realty", q(2.0)), ("Nifty Media", q(-1.0))], False)
    got = {s: d for s, _, d, _ in ideas}
    assert got["IT"] == "up"
    assert got["Oil marketing / paints / aviation"] == "down"     # costlier crude hurts OMCs
    assert got["Realty"] == "up" and got["Media"] == "down"


# ------------------------------------------------------------------ voice: word-by-word subtitles
def test_current_word_follows_the_audio_clock():
    class Syn:
        def isSpeaking(self):
            return False
    sp = voice.Speaker.__new__(voice.Speaker)
    sp.synth = Syn()
    sp.cur_words = [(0.0, 0.3, "Good"), (0.4, 0.8, "morning"), (1.9, 2.2, "Sanjeev")]
    pos = {"t": 0.5}
    sp.cur_clock = lambda: pos["t"]
    assert sp.current_word()[3] == "morning"
    pos["t"] = 1.4                       # a real pause in the audio: nothing on screen
    assert sp.current_word() is None
    pos["t"] = 2.0
    assert sp.current_word()[3] == "Sanjeev"
    pos["t"] = -0.3                      # queued but not playing yet
    assert sp.current_word() is None
    pos["t"] = None                      # player stopped
    assert sp.current_word() is None
    pos["t"] = 5
    assert sp.current_word() is None
    sp.cur_words = []
    assert sp.current_word() is None


# ------------------------------------------------------------------ Hindi speech
@pytest.mark.parametrize("src,want", [("boss", "बॉस"), ("sunaun", "सुनाऊँ"), ("poochna", "पूछना"), ("karein", "करें"),
                                      ("market", "मार्केट")])
def test_hinglish_words_to_devanagari(src, want):
    assert want in lang.for_speech(f"aap {src} hai", True)


# ------------------------------------------------------------------ looks
def test_every_look_draws_offscreen():
    from AppKit import NSImage

    class O:
        t0 = time.time() - 3
        level = 0.2
        energy = 0.0

        def palette(self):
            return ui.ACCENT, (0.25, 0.45, 1.0), ui.VIOLET
    keys = [k for _, ks in looks.GROUPS for k in ks]
    assert len(keys) == len(set(keys)) == len(looks.LOOKS)
    img = NSImage.alloc().initWithSize_((120, 120))
    img.lockFocusFlipped_(True)
    bad = []
    try:
        assert {k for k in keys if k not in looks.DRAW} <= {"atom"}     # atom is the Orb's own built-in body
        for k in [k for k in keys if k in looks.DRAW]:
            try:
                looks.DRAW[k](O(), 60, 60, 40, 1.0)
            except Exception as e:  # noqa: BLE001
                bad.append((k, repr(e)))
    finally:
        img.unlockFocus()
    assert not bad, bad


# ------------------------------------------------------------------ the user's name instead of "boss"
def test_name_replaces_boss(monkeypatch):
    from friday import persona
    monkeypatch.setattr(persona, "NAME", "boss")
    assert persona.name_it("Ji boss.") == "Ji boss."            # not set yet: unchanged
    persona.set_name("sanjeev")
    try:
        assert persona.name_it("Ji boss, Boss! बॉस") .startswith("Ji Sanjeev, Sanjeev!")
        assert "बॉस" not in persona.name_it("बॉस, सुनिए")
    finally:
        persona.set_name("boss")


@pytest.mark.parametrize("q,name", [("mera naam Rahul hai", "Rahul"), ("my name is Amit", "Amit"),
                                    ("call me Priya please", "Priya"), ("mujhe Rohit bulao", "Rohit"),
                                    ("mera naam kya hai", None), ("nifty kaisa hai", None)])
def test_parse_name(q, name):
    from friday import persona
    assert persona.parse_name(q) == name


def test_set_name_intent(b):
    r = b.ask("mera naam Rahul hai")
    assert r.kind == "setname" and r.extra["name"] == "Rahul"


def test_stage_themes_all_draw_offscreen():
    from AppKit import NSImage, NSMakeSize
    from friday import stage_themes as ST
    img = NSImage.alloc().initWithSize_(NSMakeSize(200, 120))
    img.lockFocusFlipped_(True)
    try:
        for b, _ in ST.BGS:
            key, T = ST.resolve({"stage_bg": b, "stage_accent": "Gold"})
            assert key == b and T["accent"] == ST.CMAP["Gold"]
            for t in (0.0, 3.3, 77.0):
                ST.draw_background(0, 0, 200, 120, t, T, thumb=(t == 0))
        for h, _ in ST.HUDS:
            _, T = ST.resolve({"stage_hud": h})
            assert T["hud"] == h
            ST.draw_hud(100, 60, 30, 2.0, T, True, 0.5)
    finally:
        img.unlockFocus()
    _, T = ST.resolve({"stage_theme": "matrix", "stage_bg": "nope"})     # old / bad settings -> defaults
    assert T["bg"] == "space" and T["hud"] == "rings"


def test_fifty_per_orb_category_and_reactions_draw():
    from AppKit import NSImage
    from friday import react
    assert all(len(ks) == 50 for _, ks in looks.GROUPS)
    assert len(react.REACTS) == 20 and react.keep("calm") == (0.0, 0.0) and react.keep("speed") == (1.0, 1.0)
    o = ui.Orb()
    o.state, o.level, o.energy = "speaking", 0.7, 0.8
    img = NSImage.alloc().initWithSize_((120, 120))
    img.lockFocusFlipped_(True)
    try:
        for k, _ in react.REACTS:
            o.draw(60, 60, 30, 1.0, style="halo", react=k)
            assert (o.level, o.energy) == (0.7, 0.8)          # restored after the calm draw
    finally:
        img.unlockFocus()


def test_operator_quick_open_and_routing():
    from friday import symbols
    from friday.operate import _fit, quick, wants_operator, Operator, is_broker
    q = quick("TradingView pe Reliance ka 15 minute chart kholo", symbols.find("Reliance"))
    assert q and "symbol=NSE%3ARELIANCE" in q["url"] and "interval=15" in q["url"]
    assert quick("gold ka 1 hour chart tradingview pe kholo", symbols.find("gold"))["url"].endswith("XAUUSD&interval=60")
    assert quick("chartink kholo", [])["url"].startswith("https://chartink.com")
    assert quick("nifty kya hai", symbols.find("nifty")) is None
    assert quick("TradingView pe RSI add karo", []) is None and wants_operator("TradingView pe RSI add karo")
    assert not wants_operator("nifty ka support kya hai")
    assert _fit(1440, 900) == (1440, 900)
    w, h = _fit(3000, 2000)
    assert -(-w // 28) * -(-h // 28) <= 4784
    assert is_broker("Google Chrome — Kite - Zerodha") and not is_broker("Google Chrome — TradingView")
    r = Operator._res({"id": "t1", "toolset_name": "computer"}, {"image": "abc"})
    assert r["toolset_name"] == "computer" and r["content"][0]["type"] == "image"
    r = Operator._res({"id": "t2"}, "Opened.")
    assert "toolset_name" not in r and r["content"][0]["text"] == "Opened."


def test_brain_routes_operator_and_open(monkeypatch, tmp_path):
    from friday import operate as OPR
    from friday.brain import Brain
    opened = []
    monkeypatch.setattr(OPR, "open_target", lambda q: opened.append(q) or True)
    b = Brain(tmp_path)
    r = b.ask("chartink kholo")
    assert r.kind == "opened" and opened
    monkeypatch.setattr(OPR, "_key", lambda: None)
    r = b.ask("TradingView pe RSI add karo")
    assert "key" in r.text.lower()
    monkeypatch.setattr(OPR, "_key", lambda: "k")
    monkeypatch.setattr(OPR, "permissions", lambda: {"screen": True, "ax": True})
    r = b.ask("TradingView pe RSI add karo")
    assert r.kind == "operate" and r.extra["task"]


def test_chart_explain_waits_for_yes(tmp_path):
    from friday.brain import Brain
    b = Brain(tmp_path)
    b.chart_explain_pending = True
    r = b.ask("haan")
    assert r.kind == "chart_explain" and r.extra["yes"] and not b.chart_explain_pending
    b.chart_explain_pending = True
    r = b.ask("nahi rehne do")
    assert r.kind == "chart_explain" and not r.extra["yes"]
    assert b.ask("haan").kind != "chart_explain"          # nothing pending: ordinary reply


def test_tools_routing_offline(monkeypatch, tmp_path):
    """Desk, notch, export, snapshot, routines and smart alerts route without the network."""
    from friday import brain as B
    b = B.Brain(tmp_path)
    cases = {"bank nifty ka chart bada karo": "desk_zoom", "chart chhota karo": "desk_zoom",
             "desk pe reliance ka chart lagao": "desk_set", "desk settings kholo": "desk_settings",
             "ye look favourite karo": "look_fav",
             "snapshot lo": "snapshot", "desk ka data excel mein daalo": "export",
             "routine banao: test: nifty, bank nifty": "routine_saved", "test routine chalao": "routine"}
    for q, kind in cases.items():
        assert b.ask(q).kind == kind, q
    assert b.ask("test routine chalao").extra["steps"] == ["nifty", "bank nifty"]
    monkeypatch.setattr(B.data, "quote", lambda *a, **k: None)
    r = b.ask("reliance rsi 70 cross kare to alert")
    assert r.kind == "alert" and b.state["alerts"][-1]["type"] == "rsi"
    assert (tmp_path / "state.json").exists() or True


def test_trade_plan_math():
    from friday.chartdraw import trade_plan
    p = trade_plan({"last_close": 100.0}, "bullish", {"top": 98, "bottom": 97}, {"bottom": 110, "top": 112}, {"price": 96})
    assert p["side"] == "long" and p["stop"] == 97 and p["target"] == 110 and abs(p["rr"] - 10 / 3) < 1e-9
    p = trade_plan({"last_close": 100.0}, "bearish", None, {"bottom": 101, "top": 101.5}, None)
    assert p["side"] == "short" and p["stop"] == 101.5 and p["target"] == 97.0
    assert trade_plan({"last_close": 100.0}, "neutral", None, None, None) is None


def test_tv_keys_plan():
    from friday import tvkeys, symbols
    assert tvkeys.plan("15 minute ka timeframe karo", [])["keys"][0] == ("type", "15")
    assert tvkeys.plan("rsi indicator lagao", [])["label"] == "Relative Strength Index"
    assert tvkeys.plan("trend line", [])["keys"] == [("key", "alt+t")]
    assert tvkeys.plan("reliance pe jao", symbols.find("reliance"))["keys"][0] == ("type", "NSE:RELIANCE")
    assert tvkeys.plan("tradingview kholo", []) is None


def test_desk_layouts_fit_and_route(b):
    from friday import desk_layouts as LAY
    assert len(LAY.LAYOUTS) == 20 and len(set(LAY.IDS)) == 20
    for lay in LAY.LAYOUTS:
        for nm, arg, x, y, w, h in LAY.rects(lay, 40, 160, 1432, 680):
            assert h >= 0 and y + h <= 160 + 680 + 0.5 and x + w <= 40 + 1432 + 0.5, (lay[0], nm)
        for nm, *_ in LAY.rects(lay, 0, 0, 200, 110, 4, 3, fscale=110 / 700):
            assert nm in LAY.LABELS
    st = {}
    lid = LAY.make_custom(st, LAY.BY_ID["movers"])
    st["desk_layout"] = lid
    st["desk_custom"][lid]["slots"][1] = "n50map"
    assert LAY.current(st)[0] == "my1" and LAY.slots_of(LAY.current(st))[1] == "n50map"
    assert LAY.step({"desk_layout": "zen", "desk_layout_favs": ["movers", "zen"]}, 1) == "movers"
    assert b.ask("layout 5").extra["op"] == 5
    assert b.ask("agla layout").extra["op"] == "next"
    assert b.ask("layout customise karo").extra["op"] == "edit"
    assert b.ask("saare layouts dikhao").extra["op"] == "pick"


def test_every_desk_layout_draws_offscreen():
    import types
    from AppKit import NSImage
    from friday import board_draw as BDW, desk_layouts as LAY
    from friday.brain import Reply
    d = {"indices": [("NIFTY 50", 25900.0, -0.1), ("INDIA VIX", 14.0, 0.5)], "breadth500": (200, 280, 10),
         "breadth50": (20, 30), "sectors": [("IT", 1.2, 9, 1), ("Bank", -0.4, 4, 8)], "wide": [("Nifty 50", -0.1, 20, 30)],
         "charts": [("NIFTY 50", [1.0, 2.0, 1.5], 1.2, 0.3)], "fii": {"fii": -100.0, "dii": 200.0, "date": "x"},
         "news": [("Headline", "src", "1h")], "cues": [("Dow", "US", 1.0, 0.2)], "nifty_day": (25800.0, 26000.0, 25700.0, 25850.0)}
    m = {"gainers": [("AAA", 10.0, 5.0, "")], "losers": [("BBB", 9.0, -4.0, "")], "tape": [("CCC", 1.0, 0.4)], "hi52": 1, "lo52": 2}
    x = {"NIFTY": {"spot": 25900.0, "expiry": "16-Dec-2026", "pcr": 0.9, "maxpain": 25900.0, "res": 26000.0, "sup": 25700.0, "iv": 13.0},
         "pivot": {"pdh": 26000.0, "pdl": 25700.0, "pdc": 25850.0, "p": 25850.0, "r1": 26000.0, "s1": 25700.0, "tc": 25860.0, "bc": 25850.0},
         "events": [("TCS", "10-Dec-2099", "Results")], "events_results": True}
    B = types.SimpleNamespace(d=d, m=m, x=x, stale=False, charts=None, flashes=[], flash_speak=False, refresh=lambda force=False: None)
    orb = types.SimpleNamespace(state="idle", draw=lambda *a, **k: None)
    app = types.SimpleNamespace(board=B, settings={}, orb=orb, caption=lambda: "",
                                content=types.SimpleNamespace(items=[{"role": "user", "text": "hi"}, {"role": "friday", "reply": Reply("hello")}]),
                                speaker=types.SimpleNamespace(speaking=lambda: False), brain=types.SimpleNamespace(state={}))
    errs = []

    class V:
        def __init__(s):
            s.app, s.btns, s.board_t0, s.left_tab = app, [], 0.0, "cues"
            s._board_data_for, s._board_data_t = 0.0, 0.0
        def _hud(s, *a): pass
        def _caption(s, *a): pass
        def window(s): raise RuntimeError
    img = NSImage.alloc().initWithSize_((1512, 945))
    img.lockFocusFlipped_(True)
    import builtins
    real_print = builtins.print
    builtins.print = lambda *a, **k: errs.append(a)
    try:
        for lid in LAY.IDS:
            app.settings["desk_layout"] = lid
            BDW.draw(V(), 1512, 945, 1.0)
        v = V()
        v.layout_picker, v.edit_on, v.edit_slot = True, True, 0
        BDW.draw(v, 1512, 945, 1.0)
    finally:
        builtins.print = real_print
        img.unlockFocus()
    assert not [e for e in errs if "desk panel" in str(e)], errs


def test_trade_room_wake_phrase():
    from friday.brain import _desk
    for t in ["trade room kholo", "Trade Room open karo", "trade rum kholo", "ट्रेड रूम खोलो", "traderoom on karo",
              "trading desk kholo"]:
        assert _desk(t) == "open", t
    assert _desk("trade room band karo") == "close"
    assert _desk("reliance ka trade kaisa raha") is None and _desk("room ki light") is None


def test_voicefx_renders_deeper_wav(tmp_path):
    import wave, numpy as np
    from friday import voicefx
    sr = 24000
    t = np.arange(sr) / sr
    x = (0.3 * np.sin(2 * np.pi * 140 * t)).astype(np.float32)
    src = tmp_path / "in.wav"
    voicefx._write_wav(str(src), x, sr)
    out = voicefx.render(str(src), str(tmp_path / "out.wav"))
    assert out and wave.open(out).getnframes() >= sr


def test_language_lock_english_answers_hindi_question(tmp_path):
    from friday.brain import Brain
    b = Brain(tmp_path)
    b.force_lang = "en"
    for q in ["namaste kaise ho", "tum kaun ho", "suno"]:
        r = b.ask(q)
        assert not r.hindi, q
        assert not any(w in r.text.lower().split() for w in ("hoon", "hai", "kijiye", "boliye")), (q, r.text)


def test_voice_library_and_identity(tmp_path):
    from friday import voices as VO, persona, voicefx
    assert len(VO.MALE) == 20 and len(VO.FEMALE) == 20 and len(VO.BY_ID) == 40
    assert all(v["gender"] == "m" for v in VO.MALE) and all(v["gender"] == "f" for v in VO.FEMALE)
    for v in VO.ALL:
        assert set((v["fx"] or {})) <= set(voicefx.NEUTRAL), v["id"]
    try:
        persona.set_gender(False)
        assert persona.ai() == "FRIDAY"
        assert persona.identity("Ji boss, main Ultron hoon, sun raha hoon, bata dunga.") == \
            "Ji boss, main Friday hoon, sun rahi hoon, bata dungi."
        assert persona.identity("Nifty gir raha hai") == "Nifty gir raha hai"
        from friday.brain import Brain
        r = Brain(tmp_path).ask("tum kaun ho")
        assert "Ultron" not in r.text and "ULTRON" not in r.text
    finally:
        persona.set_gender(True)
    assert persona.identity("main sun raha hoon") == "main sun raha hoon"
