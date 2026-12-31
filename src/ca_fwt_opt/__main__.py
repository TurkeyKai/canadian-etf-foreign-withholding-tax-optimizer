"""Allow running as `python -m ca_fwt_opt`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
