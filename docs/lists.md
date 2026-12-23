# Lists

## Usage

`natural_list` joins items with commas and the word "and". Use the
`conjunction` argument to change that word:

```pycon
>>> import humanize
>>> humanize.natural_list(["red", "green", "blue"])
'red, green and blue'
>>> humanize.natural_list(["red", "green", "blue"], conjunction="or")
'red, green or blue'
```

## Running the tests

```shell
python -m pip install -e ".[tests]"
python -m pytest tests/test_lists.py
```

::: humanize.lists
