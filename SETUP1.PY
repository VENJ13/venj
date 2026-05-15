from setuptools import setup, find_packages

setup(
    name='computerscansecurity',  # Nom du paquet
    version='0.1',     # Version du paquet
    packages=find_packages(),  # Trouve automatiquement les packages
    install_requires=[  # Liste des dépendances
        # 'numpy', 'requests', etc.
    ],
    entry_points={  # Point d'entrée pour les scripts
        'console_scripts': [
            'mon_script=mon_module.scan8.py:main_function',
        ],
    },
    # Autres options comme l'auteur, la description, etc.
    author='Venj',
    author_email='venjjoseph@gmail.com',
    description='computerscansecurity est un outil dannalyse d antivirus',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    url='https://github.com/Venj/computerscansecurity',
    classifiers=[
        
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)