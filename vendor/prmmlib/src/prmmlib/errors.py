"""Exceptions. All inherit PRMMError so a caller can catch the family."""


class PRMMError(Exception):
    """Base for everything prmmlib raises."""


class UnknownHeading(PRMMError):
    """A heading was requested that the dataset does not contain.

    Deliberately fatal. prmm-format.md 5.1: do not snap to the nearest heading,
    do not interpolate between neighbours, and do not synthesise one from
    psi/psi+180 symmetry -- the 0 and 180 statistics are close but not identical,
    so the data is not trivially symmetric. If you need 120, ask for it.
    """


class PairingError(PRMMError):
    """A PRMM and a terrain directory do not describe the same ground."""


class FusionContractError(PRMMError):
    """A fusion implementation violates the documented contract."""


class MalformedDataset(PRMMError):
    """Files are missing, duplicated, or internally inconsistent."""
