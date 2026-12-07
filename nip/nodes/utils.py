from .base import Node
from .document import Document
from .references import LinkCreation
from .tags import Tag

STEP_INTO_NODE_TYPES = (Document, LinkCreation, Tag)


def step_into_node(node: Node):
    while isinstance(node, STEP_INTO_NODE_TYPES):
        node = node._value
    return node._parent, node


class SkipAssignNode:
    pass
