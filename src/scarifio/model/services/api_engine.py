from typing import Optional, Union, Type, Dict, List

from requests import Session

from ..core import RemoteObject
from ..enums import StructType


class ApiEngine:
    def __init__(self, base_url: str, obj_classes: Optional[List[Type[RemoteObject]]] = None):
        self._base_url = base_url
        self._session = Session()
        self._session.headers.update({'Accept': 'application/json', 'Authorization': 'Bearer {}'.format('cb7ji5AEJQypHwWxvTk5xGADyBxvt5Pm')})
        self._obj_classes: Dict[str, Type[RemoteObject]] = {}
        if obj_classes is not None:
            self.add_object_classes(obj_classes)

    def add_obj_class(self, obj_class: Type[RemoteObject]):
        self._obj_classes[obj_class.class_name] = obj_class
        obj_class.api_engine = self

    def add_object_classes(self, obj_classes: List[Type[RemoteObject]]):
        for obj_class in obj_classes:
            self.add_obj_class(obj_class)

    def get_class_by_name(self, name: str) -> Type[RemoteObject]:
        if name not in self._obj_classes:
            raise ValueError(f'Unknown object type: {name}')
        else:
            return self._obj_classes[name]

    def load_object(self, unique: Union[str, int], obj_class: Type[RemoteObject]) -> Optional[RemoteObject]:
        url = f'{self._base_url}/{obj_class.remote_key}/{unique}'
        response = self._session.get(url)
        response.raise_for_status()
        res = self._process_data(response.json())
        return res

    def save_object(self, data: dict, obj: RemoteObject):
        is_new = obj.is_new
        if is_new:
            url = f'{self._base_url}/{obj.class_remote_key}'
            response = self._session.post(url, json=data)
        else:
            url = f'{self._base_url}/{obj.class_remote_key}/{obj.id}'
            response = self._session.patch(url, json=data)

        response.raise_for_status()
        res_data = response.json()
        if is_new:
            if res_data.get('structType') != StructType.BASE_OBJECT or res_data.get('objectType') != obj.class_name:
                raise ValueError(f'Unexpected response structure for new object: {res_data}')
            else:
                obj.assign_id(res_data.get('id'))
        res = self._process_data(res_data)
        return res


    def _process_data(self, data: Optional[dict]):
        if data is None:
            return None
        elif isinstance(data, dict):
            struct_type = data.get('structType')
            if struct_type == StructType.BASE_OBJECT:
                return self._process_base_object(data)
            else:
                raise ValueError(f'Unknown struct type: {struct_type}')
        elif isinstance(data, list):
            return [self._process_data(v) for v in data]
        else:
            raise ValueError(f'Unknown data type: {type(data)}')

    def _process_base_object(self, data: dict) -> RemoteObject:
        obj_class = self._obj_classes.get(data['objectType'])
        if obj_class is None:
            raise ValueError(f'Unknown object type: {data["objectType"]}')
        else:
            return obj_class.object_from_data(data, self._process_data)


