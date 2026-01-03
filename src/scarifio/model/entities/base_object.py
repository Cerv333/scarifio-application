from datetime import datetime

from ..core import RemoteObject, Field, ReadonlyField


class BaseObject(RemoteObject):
    active = Field(bool)
    valid = ReadonlyField(bool)
    create_time = ReadonlyField(datetime)
