from datetime import datetime

from ..core import Field, ReadonlyField
from .base_object import BaseObject


class CodeBaseObject(BaseObject):
    title = Field(str, required=True)
    str_code = ReadonlyField(str)

    def __str__(self):
      return self.title

    def __repr__(self):
        return f"<{self.__class__.class_name} #{self._id} [{self.str_code}]>"
