# Extending attrs

This is an exploration on how to use `attrs` and how to extend it for a third-party extension.

## What is implemented

- Customizing how the dataclass is (de)serialized to and from dict/yaml
  - Fields are renamed with `_` replace with `-` and vice-versa
- Expanding the dataclass class
  - Add default 
- Expanding the field
  - Injecting metadata
  - (blocked) Extending the field decorator

## Designs

The common part of the extension is 
- `container.py`: The main entry-point of the attrs wrappers
  - `attrs.define` -> `container`
  - `attrs.field` -> `field`
  - Metadata 
- `utils.py`: Random utilities
- `serialization.py`, `show.py`: Specific extension modules

### Using decorators

See `data_decorator.py`

- Clear base class origin for data structure
- Highly configurable

### Using metaclass

See `data_metaclass.py`

- Avoids having to repeat the `attrs.define` decorator for all subclasses
- Less configurable on individual classes
- Forces a common base class

### Using `Annotated`

TBD: [attrs#775]

## Known limitations

- In order to use field decorators, the `attrs.field` **MUST** be used. This is a limitation on
  python itself that is unable to resolve `@<field>.decorator` without an instance of `<field>`. 
- attrs does not support extending the return type of `field()`. See [attrs#1544] for a way out and
  the issue linked within it.
- cattrs does not have helpers to use method/classmethod functions as `struct/unstruct_hook`. See
  [cattrs#746] for progress on this.
- attrs does not support `Annotated` workflow yet. See [attrs#775]
- Type-checking for classes with injected subclasses/methods is not available.
  [Pending pep](https://github.com/CarliJoy/intersection_examples/issues/53).
- Type-checking is still a challenge because of the complex interaction with default, validators,
  etc. `Annotated` workflow might help.

[attrs#1544]: https://github.com/python-attrs/attrs/issues/1533
[cattrs#746]: https://github.com/python-attrs/cattrs/issues/746
[attrs#775]: https://github.com/python-attrs/attrs/issues/1533
