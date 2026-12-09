import numpy as np
import pytest
from nip import load, load_string, nip


@nip
def load_numpy():
    return np


@nip
class _InnerModule:
    def __init__(self, value: int):
        self.value = value

    def parameters(self):
        return [self.value]


@nip
class _OuterModel:
    def __init__(self, inner, extra=None):
        self.inner = inner
        self.extra = extra

    def parameters(self):
        return self.inner.parameters()


def test_inline():
    np.random.seed(42)
    a = np.random.random((3, 4))
    b = np.ones((3, 4)) * 5
    c = a + b
    np.random.seed(42)
    res = load("features/inline/configs/inline_config.nip")

    assert res["main"] == "Hello World!"
    assert res["iqwe"] == 2
    assert res["sdkichabskjchskjdhb"] == np
    assert res["other"] == "hey ho Hello World!"
    assert res["other_int"] == 7
    assert np.all(res["array"] == a)
    assert np.all(res["array_2"] == b)
    assert np.all(res["array_3"] == c)


def test_inline_method_on_linked_child():
    config = """
inner: &inner !_InnerModule
  value: 7

model: &model !_OuterModel
  inner: *inner

params: `model.inner.parameters()`
"""
    res = load_string(config)
    assert res["params"] == [7]


def test_inline_method_on_linked_child_without_root_link():
    config = """
inner: &inner !_InnerModule
  value: 9

model: !_OuterModel
  inner: *inner

params: `model.inner.parameters()`
"""
    res = load_string(config)
    assert res["params"] == [9]


def test_inline_path_access_prefixes():
    config = """
section:
  sub: !_InnerModule
    value: 5

obj_no_link: !_InnerModule
  value: 11

val_from_config: `section.sub.value`
val_from_method: `section.sub.parameters()`
val_mixed: `section.sub.value + section.sub.parameters()[0]`
top_level_method: `obj_no_link.parameters()`
"""
    res = load_string(config)
    assert res["val_from_config"] == 5
    assert res["val_from_method"] == [5]
    assert res["val_mixed"] == 10
    assert res["top_level_method"] == [11]


def test_inline_multiple_chains_same_prefix():
    config = """
inner_a: &inner_a !_InnerModule
  value: 3

inner_b: &inner_b !_InnerModule
  value: 4

model: !_OuterModel
  inner: *inner_a
  extra: *inner_b

combined: `model.inner.parameters() + model.extra.parameters()`
"""
    res = load_string(config)
    assert res["combined"] == [3, 4]


def test_inline_context_isolation():
    for leaked_name in ("constructor", "root", "namespace", "self"):
        with pytest.raises(NameError):
            load_string(f"val: `{leaked_name}`\n")


def test_inline_comprehension_uses_context():
    config = """
factor: &factor 3
items: &items [1, 2, 4]
scaled: `[x * factor for x in items]`
"""
    res = load_string(config)
    assert res["scaled"] == [3, 6, 12]

