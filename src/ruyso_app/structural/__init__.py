"""
User-written structural models: equations in, parameters estimated by
maximum likelihood or Bayesian sampling.

GUI-free and kept out of ``nodes/`` so it may import numpy at module
level; ``nodes/structural.py`` imports it lazily inside ``run()``.

- ``model.py``       -> parse equations, map symbols to columns, generate
                        the numpy likelihood with exact gradients
- ``samplers.py``    -> optimiser, Laplace, Metropolis, ensemble, NUTS
- ``diagnostics.py`` -> R-hat, ESS, MCSE, posterior summary
- ``estimate.py``    -> the driver ``structural_estimate`` calls
"""

#: Mapping-table value marking a symbol as a parameter. Lives here, not in
#: ``model.py``, so ``nodes/structural.py`` can name it without importing numpy.
PARAMETER = "‹parameter›"
