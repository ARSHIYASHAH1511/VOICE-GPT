from typing import Callable
import inspect

TOOLS = {}


def tool(fn: Callable):

    TOOLS[fn.__name__] = fn

    return fn


@tool
async def get_weather(city: str):

    return {"city": city, "temperature": 24, "condition": "Sunny"}


@tool
async def search_docs(query: str):

    return {"results": [f"Found result for '{query}'"]}


@tool
async def get_calendar():

    return {"next_event": "Hackathon Demo at 2 PM"}


async def execute(name: str, args: dict):

    if name not in TOOLS:
        raise Exception(f"Unknown tool {name}")

    fn = TOOLS[name]

    return await fn(**args)


def tool_declarations():
    """
    Convert Python functions into Gemini function declarations.
    """

    declarations = []

    for fn in TOOLS.values():
        sig = inspect.signature(fn)

        properties = {}

        required = []

        for name, param in sig.parameters.items():
            properties[name] = {"type": "string"}

            required.append(name)

        declarations.append(
            {
                "name": fn.__name__,
                "description": fn.__doc__ or "",
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            }
        )

    return declarations
