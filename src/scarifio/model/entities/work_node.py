from __future__ import annotations

from ..core import Field, ReadonlyField
from .base_object import BaseObject
from .node_type import NodeType


class WorkNode(BaseObject):
    REMOTE_KEY = 'work-nodes'

    title = Field(str, required=True)
    note_type = Field(NodeType, required=True)
    parent = Field('WorkNode')

    def __str__(self):
      return self.title
