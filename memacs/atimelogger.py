#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Time-stamp: <2025-10-15 16:40:00 junghan>

"""
Memacs module for aTimeLogger database

This module parses SQLite database from aTimeLogger app
and generates Org-mode entries with time tracking information.

Input: database.db3 (aTimeLogger SQLite database)
Output: Org-mode file with time tracking entries

Example output:
* 2025-10-15 화요일
** 09:00-11:30 DEEPWORK 🎯
   :PROPERTIES:
   :ID: timelog_20251015_001
   :CATEGORY: work
   :DURATION: 2.5h
   :ACTIVITY_TYPE: work
   :END:
"""

import logging
import os
import sqlite3
import sys
import time
from datetime import datetime

from orgformat import OrgFormat

from memacs.lib.memacs import Memacs
from memacs.lib.orgproperty import OrgProperties


class AtimeloggerMemacs(Memacs):
    """
    Memacs module for aTimeLogger database
    """

    def _parser_add_arguments(self):
        """
        Add module-specific arguments
        """
        Memacs._parser_add_arguments(self)

        self._parser.add_argument(
            "-d", "--database",
            dest="database_file",
            required=True,
            help="Path to aTimeLogger database.db3 file"
        )
        
        self._parser.add_argument(
            "--category-filter",
            dest="category_filter",
            nargs="+",
            help="Filter by categories (e.g., --category-filter DEEPWORK Reading)"
        )
        
        self._parser.add_argument(
            "--min-duration",
            dest="min_duration",
            type=float,
            default=0.0,
            help="Minimum duration in hours (default: 0.0)"
        )

    def _parser_parse_args(self):
        """
        Parse and validate arguments
        """
        Memacs._parser_parse_args(self)
        
        if not os.path.isfile(self._args.database_file):
            self._parser.error(f"Database file not found: {self._args.database_file}")

    def _format_duration(self, seconds):
        """
        Format duration from seconds to readable format
        
        @param seconds: duration in seconds
        @return: formatted string (e.g., "2.5h")
        """
        hours = seconds / 3600.0
        return f"{hours:.2f}h"

    def _get_activity_emoji(self, activity_type):
        """
        Get emoji for activity type
        
        @param activity_type: activity category name
        @return: emoji string
        """
        emoji_map = {
            'DEEPWORK': '🎯',
            'Reading': '📚',
            'Meeting': '👥',
            'Email': '📧',
            'Break': '☕',
            'Exercise': '🏋️',
            'Sleep': '😴',
            'Family': '👨‍👩‍👧‍👦',
            'Study': '📖',
            'Writing': '✍️',
        }
        return emoji_map.get(activity_type, '⏱️')

    def _main(self):
        """
        Main processing logic
        """
        logging.info(f"Processing aTimeLogger database: {self._args.database_file}")
        
        try:
            conn = sqlite3.connect(self._args.database_file)
            cursor = conn.cursor()
            
            # Query: Get all time tracking entries
            # aTimeLogger schema: activity_type, time_interval
            query = """
                SELECT 
                    at.name as activity_type,
                    ti.start,
                    ti.finish,
                    ti.comment,
                    at.color
                FROM time_interval2 ti
                LEFT JOIN activity_type at ON ti.activity_type_id = at.id
                WHERE ti.finish IS NOT NULL 
                  AND ti.is_deleted = 0
                ORDER BY ti.start DESC
            """
            
            cursor.execute(query)
            rows = cursor.fetchall()
            
            logging.info(f"Found {len(rows)} time tracking entries")
            
            processed_count = 0
            
            for row in rows:
                activity_type, from_time, to_time, comment, color = row
                
                # Timestamps are already in seconds
                start_timestamp = float(from_time)
                end_timestamp = float(to_time)
                duration_seconds = end_timestamp - start_timestamp
                
                # Filter by category if specified
                if self._args.category_filter:
                    if activity_type not in self._args.category_filter:
                        continue
                
                # Filter by minimum duration
                duration_hours = duration_seconds / 3600.0
                if duration_hours < self._args.min_duration:
                    continue
                
                # Convert to struct_time for Org format
                start_time = time.localtime(start_timestamp)
                end_time = time.localtime(end_timestamp)
                
                # Create output string
                emoji = self._get_activity_emoji(activity_type)
                output = f"{OrgFormat.date(start_time, show_time=True)}"
                output += f"--{OrgFormat.date(end_time, show_time=True)} "
                output += f"{activity_type} {emoji}"
                
                if comment:
                    output += f": {comment}"
                
                # Create properties
                data_for_hashing = f"{start_timestamp}_{end_timestamp}_{activity_type}"
                properties = OrgProperties(data_for_hashing=data_for_hashing)
                properties.add("CATEGORY", activity_type if activity_type else "unknown")
                properties.add("DURATION", self._format_duration(duration_seconds))
                properties.add("SOURCE", "atimelogger")
                
                if comment:
                    properties.add("COMMENT", comment)
                
                # Write Org entry
                self._writer.write_org_subitem(
                    timestamp=OrgFormat.date(start_time, show_time=True),
                    output=output,
                    properties=properties
                )
                
                processed_count += 1
            
            conn.close()
            
            logging.info(f"Processed {processed_count} entries")
            
        except sqlite3.Error as e:
            logging.error(f"SQLite error: {e}")
            sys.exit(1)
        except Exception as e:
            logging.error(f"Error processing database: {e}")
            sys.exit(1)


# Entry point moved to bin/memacs_atimelogger.py
