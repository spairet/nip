def _product_expected():
    # Unnamed iterators are ordered by name `_0`, `_1`, ...; the last group varies fastest.
    expected = []
    for i in (1, 2, 3):
        for j in (4, 5, 6):
            shared = {"const": 1, "iter": i}
            expected.append(
                {
                    "a": shared,
                    "b": {
                        "a_copy": shared,
                        "other": j,
                        "label": f"{i}-{j}",
                    },
                }
            )
    return expected


def test_load_iterable_values():
    from nip import load

    assert list(load("features/iterable/configs/product.nip")) == _product_expected()


def test_listed_parse_keeps_each_snapshot():
    from nip import parse

    configs = list(parse("features/iterable/configs/product.nip"))
    assert len(configs) == 9
    assert len({id(config) for config in configs}) == 9

    for config, expected in zip(configs, _product_expected()):
        obj = config.construct()
        assert obj["a"] is obj["b"]["a_copy"]
        assert obj == expected


def test_snapshot_mutation_stays_local():
    from nip import parse

    configs = list(parse("features/iterable/configs/product.nip"))
    configs[0]["a"]["const"] = 99

    assert configs[0].construct()["a"]["const"] == 99
    assert configs[0].construct()["b"]["a_copy"]["const"] == 99
    assert configs[1].construct()["a"]["const"] == 1
    assert configs[1].construct()["b"]["label"] == "1-5"


def test_snapshots_do_not_share_iterated_values():
    from nip import parse

    configs = list(parse("features/iterable/configs/nested.nip"))
    assert [config.construct() for config in configs] == [
        {"item": {"name": "first"}, "n": 1},
        {"item": {"name": "first"}, "n": 2},
        {"item": {"name": "second"}, "n": 1},
        {"item": {"name": "second"}, "n": 2},
    ]

    configs[0]["item"]["name"] = "changed"
    assert configs[0].construct() == {"item": {"name": "changed"}, "n": 1}
    assert configs[1].construct() == {"item": {"name": "first"}, "n": 2}


def test_iteration_over_nodes():
    from nip import load, parse

    expected = []
    for name, width in (("first", 1), ("second", 2)):
        for k in (10, 20):
            choice = {"name": name, "params": {"width": width}}
            expected.append({"choice": choice, "ref": choice, "k": k})

    configs = list(parse("features/iterable/configs/nodes.nip"))
    assert len({id(config) for config in configs}) == 4
    assert configs[0]["choice"] is not configs[1]["choice"]

    for config, item in zip(configs, expected):
        obj = config.construct()
        assert obj["choice"] is obj["ref"]
        assert obj == item

    assert list(load("features/iterable/configs/nodes.nip")) == expected

    configs[0]["choice"]["params"]["width"] = 99
    assert configs[0].construct()["choice"]["params"]["width"] == 99
    assert configs[0].construct()["ref"]["params"]["width"] == 99
    assert configs[1].construct()["choice"]["params"]["width"] == 1


def test_named_iterators_stay_synced():
    from nip import parse

    # `_2` sorts before `axis`, and the last group varies fastest.
    configs = list(parse("features/iterable/configs/synced.nip"))
    assert [config.construct() for config in configs] == [
        {"x": 1, "y": 10, "z": 100},
        {"x": 2, "y": 20, "z": 100},
        {"x": 1, "y": 10, "z": 200},
        {"x": 2, "y": 20, "z": 200},
    ]


def test_parse_string_listed_snapshots():
    from nip import parse_string

    configs = list(parse_string("value: @ [10, 20]\n"))
    assert configs[0] is not configs[1]
    assert [config.construct() for config in configs] == [{"value": 10}, {"value": 20}]

    configs[0]["value"] = 0
    assert configs[0].construct()["value"] == 0
    assert configs[1].construct()["value"] == 20
