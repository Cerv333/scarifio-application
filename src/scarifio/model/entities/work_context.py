from ..core import Field, ReadonlyField
from .base_object import BaseObject


class WorkContext(BaseObject):
    REMOTE_KEY = 'work-contexts'

    title = Field(str, required=True)
    is_commercial = Field(bool, required=True)

    def __str__(self):
      return self.title
