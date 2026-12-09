def test_implicit():
    from nip import load

    res = load("features/fstrings/configs/fstrings.nip")
    expected = {
        "first_name": "Ilya",
        "second_name": "Vasiliev",
        "call": "Your highness the great and beautiful lord, Ilya Vasiliev",
        "implicit": "{first_name} the {second_name}",  # implicit fstrings are not supported
    }
    assert res == expected


def test_iter_fstrings():
    from nip import load

    iter_values = [1, 2, 3]
    for config, value in zip(load("features/fstrings/configs/iter_fstrings.nip"), iter_values):
        assert "main" in config
        assert config["main"]["first"] == value
        assert config["main"]["name"] == f"name_{value}"


def test_fstring_linked_child_and_isolation():
    import pytest
    from nip import load_string, nip

    @nip
    class _FStrChild:
        def __init__(self, tag: str):
            self.tag = tag

        def label(self):
            return f"<{self.tag}>"

    @nip
    class _FStrParent:
        def __init__(self, child):
            self.child = child

    config = """
child: &child !_FStrChild
  tag: "ok"

parent: &parent !_FStrParent
  child: *child

text: f"res={parent.child.label()}"
"""
    res = load_string(config)
    assert res["text"] == "res=<ok>"

    with pytest.raises(NameError):
        load_string('text: f"{constructor}"\n')

