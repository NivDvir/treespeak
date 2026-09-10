from growing_tree import count_lines

def test_empty_is_no_lines():
    assert count_lines(b"") == 0

def test_a_nul_in_the_first_8kb_is_binary():
    assert count_lines(b"a\nb\n" + b"\x00" + b"c\n") == 0
    assert count_lines(b"x\n" * 4000 + b"\x00" + b"y") == 0

def test_a_nul_past_the_first_8kb_is_not_looked_for():
    assert count_lines(b"x\n" * 5000 + b"\x00") == 5001

def test_a_trailing_newline_is_not_an_extra_line():
    assert count_lines(b"a\nb\nc\n") == 3

def test_a_missing_trailing_newline_still_counts():
    assert count_lines(b"a\nb\nc") == 3
    assert count_lines(b"a") == 1
