import pytest

from C_DefineParser import Parser


def test_cast_in_macro(tmp_path):
    header = tmp_path / "example.h"
    header.write_text(
        "#define VAL_BASE_ID0 0x1\n"
        "#define VAL_ENTRY_SIZE 0x100\n"
        "#define VAL(N) ((VAL_BASE_ID0 + VAL_ENTRY_SIZE * (U32)N) >> 0)\n"
    )
    parser = Parser()
    with parser.read_h(header):
        for n in (0, 1, 2):
            token = parser.expand_token(f"VAL({n})")
            assert parser.cdef.try_eval_num(token) == 1 + 256 * n


@pytest.mark.parametrize("expression, expected", [
    ("2 * (U8)0x101", 2),
    ("(U16)1 << (U32)(15)", 32768),
    ("(U8)(255 + (U16)2) + 2", 3),
    ("(U64)(U8)-1", 255),
    ("sizeof(U32) + (U8)1", 5),
])
def test_cast_precedence(expression, expected):
    assert Parser().cdef.try_eval_num(expression) == expected


def test_cast_of_macro_call():
    parser = Parser()
    parser.insert_define("BIT", params=["n"], token="(1 << (n))")
    assert parser.cdef.try_eval_num("1 + (U8)BIT (8)") == 1
