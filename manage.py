#!/usr/bin/env python
"""Djangov ukaz za upravljanje projekta."""
import os
import sys


def main():
    """Zažene ukaz za upravljanje."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Djanga ni mogoče uvoziti. Preveri, ali je nameščen in "
            "ali je virtualno okolje aktivirano."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
