# Mars Escape 3000

My 2016 PyWeek entry, packaged for Python 3.12. Extract the game, dig with WASD and build a rocket with E. The original pathfinder repeats its destination. The regression test documents this quirk.

[Read my notes](https://merlindigital.net/projects/mars)

## Run locally

```sh
python -m pip install -r requirements.txt pytest
python Mars_Escape.py
```

Archivo and Silkscreen are bundled with their font licence files.

## Tests

```sh
python -m pytest -q test_project.py
```

The portfolio pins this repository to a reviewed commit. Changes here are tested independently before integration.
