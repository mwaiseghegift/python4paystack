from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# The version comes from the git tag, through setuptools_scm in pyproject.toml.
setup(name='paystack4python',
    description='Python wrapper for Paystack API',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/mwaiseghegift/python4paystack',
    author='Gift Mwaiseghe',
    author_email='mwaiseghe.dev@gmail.com',
    license='MIT',
    python_requires='>=3.8',
    install_requires=[
        'requests'
    ],
    packages=find_packages(include=['paystack4python']),
    zip_safe=False,
)
