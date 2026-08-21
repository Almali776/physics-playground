"""Every demo lives in a package here.

Discovery is automatic (see :mod:`playground.registry`): create a package,
export a ``Demo`` instance called ``DEMO``, and it appears on the site. Nothing
outside your own directory ever needs editing.

Packages beginning with ``_`` are ignored, which is why ``_template/`` can sit
here as a scaffold to copy.
"""
