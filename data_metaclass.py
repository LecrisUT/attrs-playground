from container import container, field


class MyMeta(type):
    def __new__(cls, name, bases, _dict, **kwargs):
        if "__attrs_attrs__" in _dict:
            # Inside `attrs.define` loop, do nothing special to avoid recursion
            # https://github.com/python-attrs/attrs/issues/465
            return super().__new__(cls, name, bases, _dict)
        return container(super().__new__(cls, name, bases, _dict), **kwargs)


class MyBase(metaclass=MyMeta):
    pass


class Example(MyBase):
    some_field: str


class Example2(Example):
    overwritten_field: list[int] = field(default=None)

    @overwritten_field.to_raw
    @staticmethod
    def _overwritten_field_to_raw(value: list[int], attribute):
        if len(value) == 0:
            return None
        if len(value) == 1:
            return value[0]
        return value

    @overwritten_field.from_raw
    @staticmethod
    def _overwritten_field_from_raw(value: int | list[int], attribute, ret_type):
        if not isinstance(value, list):
            value = [value]
        return value

    @overwritten_field.show
    def _overwritten_field_show(self, attribute, value, indent: int = 0):
        if not value:
            return
        print_value = Example2._overwritten_field_to_raw(value, attribute)
        if print_value:
            print(f"{' ' * indent}{attribute.name}: {print_value}")


if __name__ == "__main__":
    data = Example.from_yaml("""
    some-field: val
    """)
    print(f"repr: {data}")
    print(f"yaml: {data.to_yaml()}")
    print("show:")
    data.show()
    print()
    data2_with_normalization = Example2.from_yaml("""
    some-field: val
    overwritten-field: 1
    """)
    print(f"repr: {data2_with_normalization}")
    print(f"yaml: {data2_with_normalization.to_yaml()}")
    print("show:")
    data2_with_normalization.show()
    print()
    data2_with_default = Example2.from_yaml("""
    some-field: val
    """)
    print(f"repr: {data2_with_default}")
    print(f"yaml: {data2_with_default.to_yaml()}")
    print("show:")
    data2_with_default.show()
    print()
