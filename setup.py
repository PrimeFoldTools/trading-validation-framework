from setuptools import setup

setup(
    name="trading-validation-framework",
    version="1.0.0",
    description="Professional-grade trading strategy validation. 7-layer testing framework.",
    author="PrimeFold Trading",
    url="https://github.com/PrimeFoldTools/trading-validation-framework",
    py_modules=["validation"],
    install_requires=["numpy", "pandas"],
    python_requires=">=3.9",
    license="MIT",
)
