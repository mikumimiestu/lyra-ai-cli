from setuptools import setup

setup(
    name="amagi-cli",
    version="2.12.25",
    description="AstByte Lyra CLI chat client with memory, system time, background reminders, and agentic capabilities",

    py_modules=["app", "styling", "spinner", "tools", "config", "memory", "reminder", "connect"],

    install_requires=[
        "requests",
        "prompt_toolkit>=3.0.36,<4",
    ],
    entry_points={
        "console_scripts": [
            "amagi=app:main",
        ],
    },
    python_requires=">=3.7",
)
