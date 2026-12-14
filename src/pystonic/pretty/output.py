from collections.abc import Sequence
from datetime import datetime

from humanize import naturaltime
from pydantic import BaseModel
from rich import box
from rich.console import Console
from rich.table import Column, Table

console = Console()


def print_model(item: BaseModel, fields: list[str] | None = None):
    fields = fields or [x for x in item.__class__.model_fields]

    table = Table(Column("Field", justify="left"), Column("Value", justify="left"))

    for field in fields:
        table.add_row(field, str(getattr(item, field)))

    console.print(table)


def print_models(
    items: Sequence[BaseModel],
    fields: list[str | Column] | None = None,
    title: str | None = None,
    box: box.Box | None = box.HEAVY_HEAD,
    show_lines: bool = False,
):
    if not items:
        console.print("No items", style="yellow")
        return
    if not fields:
        fields = [x for x in items[0].__class__.model_fields] if items else []

    model_fields = [x if isinstance(x, str) else str(x.header) for x in fields]
    headers = [Column(x) if isinstance(x, str) else x for x in fields]

    table = Table(*headers, title=title, box=box, show_lines=show_lines)
    for item in items:
        table.add_row(*[_parse_field(getattr(item, x)) for x in model_fields])
    console.print(table)


def _parse_field(value) -> str:
    if isinstance(value, datetime):
        return naturaltime(value)
    return str(value)


def print_dict_list(data: list[dict], keys: list[str] | None = None):
    if not data:
        console.print("No items", style="yellow")
        return

    if keys:
        headers = [Column(x) for x in keys]
    else:
        headers = [Column(x) if isinstance(x, str) else str(x) for x in data[0]]

    table = Table(*headers, show_lines=True)
    for item in data:
        table.add_row(*[str(item.get(x)) for x in item])
    console.print(table)
