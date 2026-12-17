"""Module containing end-to-end tests for the Jack compiler."""

from pathlib import Path

from jack_compiler.jack_compiler import main


def test_do_with_nested_call_keeps_inner_return_value(tmp_path: Path) -> None:
    """Test that only the outer call of a do statement discards its value.

    The return value of a call used as an argument must stay on the stack
    for the outer call; only the outer call's value is popped to temp 0.

    Args:
        tmp_path (Path): Path to temporary directory
    """
    jack_path = tmp_path.joinpath("Main.jack")
    jack_path.write_text(
        "class Main {\n"
        "  function void main() {\n"
        "    var String s;\n"
        "    let s = String.new(1);\n"
        "    do Output.printInt(s.length());\n"
        "    return;\n"
        "  }\n"
        "}\n",
        encoding="utf-8",
    )

    main(jack_path)

    result = [
        line.strip()
        for line in jack_path.with_suffix(".vm")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    expected = [
        "function Main.main 1",
        "push constant 1",
        "call String.new 1",
        "pop local 0",
        "push local 0",
        "call String.length 1",
        "call Output.printInt 1",
        "pop temp 0",
        "push constant 0",
        "return",
    ]
    assert result == expected
