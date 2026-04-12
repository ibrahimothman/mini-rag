# Project structure

Generated snapshot of the repository layout, excluding `docker/mongodb/`.

```text
mini-rag-app
|-- docker
|   |-- .gitignore
|   `-- docker-compose.yml
|-- src
|   |-- .env
|   |-- .env.example
|   |-- .gitignore
|   |-- assets
|   |   |-- files
|   |-- controllers
|   |   |-- __init__.py
|   |   |-- BaseController.py
|   |   |-- FileProcessController.py
|   |   |-- FileUploadController.py
|   |   `-- ProjectController.py
|   |-- exceptions
|   |   `-- FileException.py
|   |-- factories
|   |   |-- __init__.py
|   |   `-- LoaderFactory.py
|   |-- main.py
|   |-- models
|   |   |-- __init__.py
|   |   |-- BaseDataModel.py
|   |   |-- DataChunk.py
|   |   |-- Project.py
|   |   `-- enums
|   |       |-- __init__.py
|   |       |-- ProcessingEnum.py
|   |       `-- ResponseEnum.py
|   |-- requirements.txt
|   |-- routes
|   |   |-- __init__.py
|   |   |-- base.py
|   |   |-- data.py
|   |   `-- schemas
|   |       |-- __init__.py
|   |       `-- data.py
|   `-- utils
|       |-- __init__.py
|       `-- config.py
|-- LICENSE
|-- PROJECT_STRUCTURE.md
`-- README.md
```

