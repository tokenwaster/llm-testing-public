for ch in ["\xa0", "\u3000", "\u2003", "\x0b", "\x0c", "\r", "\n", "\t", " ", "\x1c", "\x85", "\u200b", "\ufeff", "\u2028"]:
    s = "a" + ch + "b"
    print(repr(ch), "isspace:", ch.isspace(), "split() ->", repr(s.split()), "split(' ') ->", repr(s.split(" ")))
