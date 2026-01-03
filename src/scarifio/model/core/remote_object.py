from  __future__ import annotations

from datetime import datetime
from typing import TypeVar, Type, Generic, Union, Dict, Any, Callable, List, Optional

from scarifio.model.utils.formatting import to_camel_case

T = TypeVar("T")

UNSET = object()


type_loaders = {
    datetime: lambda x, callback: datetime.fromisoformat(x),
    dict: lambda x, callback: callback(x)
}

type_savers = {
    datetime: lambda x: x.isoformat()
}

class ReadonlyField(Generic[T]):
    def __init__(self, field_type: Union[Type[T], str] = str, remote_key: str = None, default: Union[any, Callable[[], any]] = None):
        self._name = None
        self._field_type = field_type if not isinstance(field_type, str) else None
        self._field_type_str = field_type if isinstance(field_type, str) else None
        self._remote_key = remote_key
        self._required = False
        self._default = default
        self._owner = None

    def __set_name__(self, owner: Type[RemoteObject], name: str):
        self._name = name
        self._owner = owner
        if self._remote_key is None:
            self._remote_key = to_camel_case(name)

    @property
    def remote_key(self) -> str:
        return self._remote_key

    @property
    def name(self) -> str:
        return self._name

    @property
    def field_type(self) -> Type[T]:
        if self._field_type is None:
            self._field_type = self._owner._api_engine.get_class_by_name(self._field_type_str)
        return self._field_type

    @property
    def required(self) -> bool:
        return self._required

    @property
    def default(self) -> Union[any, Callable[[], any]]:
        return self._default

    def __get__(self, instance: RemoteObject, owner: Type[RemoteObject]) -> T:
        if instance is None:
            return self
        else:
            if not instance._is_loaded and instance._id is not None:
                instance._load()
            if instance._edited and self._name in instance._edited:
                return instance._edited[self._name]
            else:
                return instance._data.get(self.name)


class Field(ReadonlyField):
    def __init__(self, field_type: Union[Type[T], str], remote_key: str = None, required: bool = False):
        super().__init__(field_type, remote_key)
        self._required = required

    def __set__(self, instance: RemoteObject, value: T):
        if not instance._is_loaded and instance._id is not None:
            instance._load()

        if instance._data is not None and value == instance._data.get(self._name):
            if instance._edited is not None and self._name in instance._edited:
                del instance._edited[self._name]
                if not instance._edited:
                    instance._edited = None
        else:
            if instance._edited is None:
                instance._edited = {}
            instance._edited[self._name] = value


class EntityMeta(type):
    def __new__(mcls, name, bases, namespace):
        fields = {}

        for base in bases:
            if hasattr(base, "_fields"):
                fields.update(base._fields)

        for attr, value in namespace.items():
            if isinstance(value, ReadonlyField):
                fields[attr] = value

        cls = super().__new__(mcls, name, bases, namespace)
        cls._fields = fields
        cls._remote_key = namespace.get("REMOTE_KEY")
        cls._class_name = namespace.get("CLASS_NAME") or name
        cls._api_engine = None
        return cls

    @property
    def remote_key(cls) -> str:
        return cls._remote_key

    @property
    def class_name(cls) -> str:
        return cls._class_name

    @property
    def api_engine(cls) -> 'ApiEngine':
        return cls._api_engine

    @api_engine.setter
    def api_engine(cls, value: 'ApiEngine'):
        cls._api_engine = value


class RemoteObject(metaclass=EntityMeta):
    _api_engine = None
    _objects: Dict[int, RemoteObject] = {}
    REMOTE_KEY = None
    CLASS_NAME = None

    def __init__(self, _id: Optional[int] = None):
        self._id = _id
        self._data = None
        self._edited = None
        self._is_loaded = False
        if self._id is None:
            self._init_default()

    @classmethod
    def get_by_id(cls, obj_id: int, required: bool = False, force: bool = False) -> RemoteObject:
        if not force:
            res = cls._objects.get(obj_id)
            if res is not None:
                return res
        obj = cls._api_engine.load_object(obj_id, cls)
        return obj

    @classmethod
    def get_remote_key(cls) -> str:
        return cls.REMOTE_KEY

    @classmethod
    def _establish_object(cls, obj_id: int) -> RemoteObject:
        obj = cls._objects.get(obj_id)
        if obj is None:
            obj = cls(obj_id)
            cls._objects[obj_id] = obj
        return obj

    @classmethod
    def object_from_data(cls, data: dict, callback: Callable[[Union[List[any], Dict[str, any]]], any]) -> RemoteObject:
        obj = cls._establish_object(data['id'])
        obj._accept_data(data, callback)
        return obj

    def __str__(self):
        return repr(self)

    def __repr__(self):
        return f"<{self.__class__.class_name} #{self._id}>"

    @property
    def class_name(self) -> str:
        return self.__class__.class_name

    @property
    def class_remote_key(self) -> str:
        return self.__class__.remote_key

    @property
    def is_dirty(self) -> bool:
        return self._edited is not None

    @property
    def is_new(self) -> bool:
        return self._id is None

    @property
    def id(self) -> Optional[int]:
        return self._id

    def clear_edit(self):
        self._edited = None

    def save(self, cascade: bool = True) -> bool:
        if self.is_dirty:
            data = {}
            cls = self.__class__
            for field in cls._fields.values():
                if field.name in self._edited:
                    value = self._edited[field.name]
                    if value is None:
                        if field.required:
                            raise ValueError(f"Field {field.name} is required")
                    else:
                        if isinstance(value, RemoteObject):
                            if value.id is None:
                                if cascade:
                                    value.save(cascade)
                                else:
                                    raise ValueError(f"Field {field.name} is not created yet")
                            value = value.id
                        else:
                            value_class = field.field_type
                            type_saver = type_savers.get(value_class)
                            if type_saver is not None:
                                value = type_saver(value)
                    data[field.remote_key] = value
                elif self._id is None and field.required:
                    raise ValueError(f"Field {field.name} is required")
            self._api_engine.save_object(data, self)
            self._edited = None
            return True
        else:
            return False

    def assign_id(self, obj_id: int):
        if self._id is not None:
            raise ValueError("Object already has an id")
        elif obj_id is None:
            raise ValueError("Cannot assign None id")
        elif obj_id in self._objects:
            raise ValueError(f"Id {obj_id} already used by another object")
        else:
            self._id = obj_id
            self._objects[obj_id] = self

    def _accept_data(self, data: dict, callback: Callable[[Union[List[any], Dict[str, any]]], any]):
        self._data = {}
        cls = self.__class__
        for field in cls._fields.values():
            raw_value = data.get(field.remote_key)
            value_class = field.field_type
            if issubclass(value_class, RemoteObject):
                if isinstance(raw_value, dict):
                    value = callback(raw_value)
                else:
                    value = value_class._establish_object(raw_value)
            else:
                type_loader = type_loaders.get(value_class)
                if type_loader is not None:
                    value = type_loaders[value_class](raw_value, callback)
                else:
                    value = value_class(raw_value)
            self._data[field.name] = value
        self._is_loaded = True

    def _load(self):
        if self._id is not None:
            self._api_engine.load_object(self._id, self.__class__)
        else:
            raise ValueError("Cannot load an object without an id")

    def _init_default(self) -> None:
        cls = self.__class__
        self._edited = {f.name: f.default() if callable(f.default) else f.default for f in cls._fields.values() if f.default is not None}
