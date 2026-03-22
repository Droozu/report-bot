from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Базовый класс модели Pydantic, который запрещает дополнительные поля
    и обеспечивает строгую валидацию типов.

    args:
    - extra="forbid": запрещает дополнительные поля, не определенные в модели.
    - str_strip_whitespace=True: автоматически удаляет начальные и конечные пробелы из строковых
    полей.
    - populate_by_name=True: позволяет заполнять модель данными, используя имена полей, даже если
    они отличаются от имен атрибутов модели.
    - validate_assignment=True: обеспечивает валидацию данных при присвоении новых значений
    атрибутам модели после ее создания.

    returns:
    - ConfigDict: объект конфигурации модели Pydantic с указанными параметрами.
    """
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        populate_by_name=True,
        validate_assignment=True,
    )
