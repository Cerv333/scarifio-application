from ..core import Field, ReadonlyField
from .code_base_object import CodeBaseObject
from .work_context import WorkContext


class NodeType(CodeBaseObject):
    REMOTE_KEY = 'node-types'

    work_context = Field(WorkContext, required=True)
