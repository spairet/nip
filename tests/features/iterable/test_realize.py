def test_realize_replaces_iter_with_selected_value():
    from nip.nodes.iter_node import Iter
    from nip.parser.parser import Parser

    parser = Parser()
    tree = parser.parse_string("x: @ [1, 2]\ny: @ [10, 20]\n")
    parser.iterators[0]._realize(1)

    assert not isinstance(tree["x"], Iter)
    assert tree["x"].to_python() == 2
    assert tree["x"]._get_root() is tree
    assert tree["x"].construct() == 2
    assert isinstance(tree["y"], Iter)


def test_realize_index_zero():
    from nip.parser.parser import Parser

    parser = Parser()
    tree = parser.parse_string("value: @ [10, 20]\n")
    parser.iterators[0]._realize(0)

    assert tree.construct() == {"value": 10}


def test_realize_without_index_uses_return_index():
    from nip.parser.parser import Parser

    parser = Parser()
    tree = parser.parse_string("value: @ [10, 20]\n")
    iterator = parser.iterators[0]
    iterator._return_index = 0
    iterator._realize()

    assert tree.construct() == {"value": 10}


def test_realize_keeps_link_target():
    from nip.parser.parser import Parser

    parser = Parser()
    tree = parser.parse_string('a: &a\n  item: &it @ [1, 2]\nb:\n  copy: *a\n  label: f"{it}"\n')
    parser.iterators[0]._realize(0)

    obj = tree.construct()
    assert obj["a"]["item"] == 1
    assert obj["a"] is obj["b"]["copy"]
    assert obj["b"]["label"] == "1"
    assert tree["a"]["item"]._get_root() is tree


def test_realize_nested_value():
    from nip.nodes.iter_node import Iter
    from nip.parser.parser import Parser

    parser = Parser()
    tree = parser.parse_string("item: @\n  -\n    name: first\n  -\n    name: second\n")
    parser.iterators[0]._realize(0)

    assert not isinstance(tree["item"], Iter)
    assert tree["item"]._get_root() is tree
    assert tree["item"].construct() == {"name": "first"}
