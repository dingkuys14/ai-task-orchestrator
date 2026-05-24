from setuptools import setup, find_packages

setup(
    name="ai-task-orchestrator",
    version="1.0.0",
    description="Multi-agent AI task orchestrator with long-chain reasoning",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "openai>=1.30.0",
        "httpx>=0.27.0",
        "pydantic>=2.7.0",
        "rich>=13.7.0",
    ],
    entry_points={
        "console_scripts": [
            "orchestrator=orchestrator.cli:main",
        ],
    },
)
