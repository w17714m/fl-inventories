proyecto-uv-flask documentation
===============================

Inventory API Demo en Flask con uv, capas SOLID, Pydantic, SQLAlchemy,
CORS, tests y cobertura 100%.

Arquitectura
------------

* ``core``: settings con pydantic-settings
* ``db``: engine, session, seed
* ``models``: entidades SQLAlchemy
* ``schemas``: contratos Pydantic (Create/Update/Replace/Out/Query)
* ``repositories``: puerto ``ProductRepository`` + adapter SQLAlchemy
* ``services``: reglas de negocio e jobs en background
* ``api``: factory, deps, validation helpers, blueprints, errors

Comandos
--------

* ``uv run task run`` — servidor Flask
* ``uv run task test`` — pytest
* ``uv run task cov`` — cobertura 100%
* ``uv run task ruff`` — lint
* ``uv run task docs`` — esta documentación

Índices
=======

* :ref:`genindex`
* :ref:`search`
