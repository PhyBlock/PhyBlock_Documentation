# Configuration file for the Sphinx documentation builder.

# -- Project information

project = 'PhyBlock'
copyright = '2025-2026, Liang Ma and the PhyBlock authors'
author = 'Liang Ma'

release = '2.0'
version = '2.0.0'

# -- General configuration

extensions = [
    'sphinx.ext.duration',
    'sphinx.ext.doctest',
    'sphinx.ext.autodoc',
    'sphinx.ext.autosummary',
    'sphinx.ext.intersphinx',
    'myst_parser',
]

source_suffix = {'.rst': 'restructuredtext', '.md': 'markdown'}
myst_enable_extensions = ['colon_fence']
myst_heading_anchors = 3

intersphinx_mapping = {
    'python': ('https://docs.python.org/3/', None),
    'sphinx': ('https://www.sphinx-doc.org/en/master/', None),
}
intersphinx_disabled_domains = ['std']

templates_path = ['_templates']

# -- Options for HTML output

html_theme = 'sphinx_rtd_theme'
html_title = 'PhyBlock Documentation'
html_static_path = ['_static']
html_theme_options = {'navigation_depth': 3}

# -- Options for EPUB output
epub_show_urls = 'footnote'
