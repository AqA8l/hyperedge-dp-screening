"""Static namespace bridge for the same selected definitions; no runtime exec."""
import intervals,grid,pm_parameters,finite_expectation,ordered_parameters
from graph_stdlib import need
from functools import lru_cache
@lru_cache(None)
def load():
    need(__debug__, 'assertions enabled')
    return vars(pm_parameters), vars(finite_expectation), vars(ordered_parameters)
