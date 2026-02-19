#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Time-stamp: <2025-10-15 16:45:00 junghan>

from memacs.atimelogger import AtimeloggerMemacs

PROG_VERSION_NUMBER = "0.1.0"
PROG_VERSION_DATE = "2025-10-15"
PROG_DESCRIPTION = "aTimeLogger database to Org-mode converter"
PROG_SHORT_DESCRIPTION = "aTimeLogger"
PROG_TAG = "atimelogger"
COPYRIGHT_YEAR = "2025"
COPYRIGHT_AUTHORS = "Junghan Kim <junghanacs@gmail.com>"

def main():
    memacs = AtimeloggerMemacs(
        prog_version=PROG_VERSION_NUMBER,
        prog_version_date=PROG_VERSION_DATE,
        prog_description=PROG_DESCRIPTION,
        prog_short_description=PROG_SHORT_DESCRIPTION,
        prog_tag=PROG_TAG,
        copyright_year=COPYRIGHT_YEAR,
        copyright_authors=COPYRIGHT_AUTHORS
    )
    memacs.handle_main()

if __name__ == "__main__":
    main()
