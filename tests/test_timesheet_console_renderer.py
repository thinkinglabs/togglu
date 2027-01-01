#!/usr/bin/env python3

import unittest
from unittest.mock import patch

import sys
import io
import locale
from datetime import date

from .context import togglu  # noqa: F401
from togglu.timesheet_console_renderer import TimesheetConsoleRenderer
from togglu.timesheet_response import TimesheetResponse, TimesheetDateEntryResponse, TimesheetClientEntryResponse


class TestTimesheetConsoleRendererTest(unittest.TestCase):

    @patch('sys.stdout', new_callable=io.StringIO)
    @patch('togglu.list_timesheet.ListTimesheet')
    def test_render_without_client(self, list_timesheet, output):
        day = date(2022, 4, 11)
        one_hour = 1000 * 60 * 60
        list_timesheet.execute.return_value = TimesheetResponse([
            TimesheetDateEntryResponse(day, [
                TimesheetClientEntryResponse(None, one_hour),
                TimesheetClientEntryResponse("Acme", 2 * one_hour)
            ])
        ], 1, 3 * one_hour)

        TimesheetConsoleRenderer(list_timesheet).render(1234)

        self.assertEqual(output.getvalue().splitlines(), [
            f'{day.strftime("%x"):<10} | {"(no client)":<30} |       1.00',
            f'{day.strftime("%x"):<10} | {"Acme":<30} |       2.00',
            'total hours: 3.00',
            'days worked: 1.00',
        ])

    @patch('togglu.list_timesheet.ListTimesheet')
    def test_render(self, list_timesheet):

        default_locale = locale.getdefaultlocale()

        try:
            # TODO move to setUp
            locale.setlocale(locale.LC_TIME, 'en_US.UTF-8')
            actual_output = io.StringIO()
            sys.stdout = actual_output

            one_hour = 1000 * 60 * 60

            list_timesheet.execute.return_value = TimesheetResponse([
                TimesheetDateEntryResponse(date.fromisoformat("2018-12-27"), [
                    TimesheetClientEntryResponse("enicious", 2.5 * one_hour),
                    TimesheetClientEntryResponse("frontile", 4 * one_hour)
                ]),
                TimesheetDateEntryResponse(date.fromisoformat("2018-12-28"), [
                    TimesheetClientEntryResponse("enicious", 1 * one_hour)
                ])
            ], 2, 7.50 * one_hour)

            sut = TimesheetConsoleRenderer(list_timesheet)
            workspace_id = 1234
            sut.render(workspace_id)

            expected_output = \
                '12/27/2018 | enicious                       |       2.50\n' \
                '12/27/2018 | frontile                       |       4.00\n' \
                '12/28/2018 | enicious                       |       1.00\n' \
                'total hours: 7.50\n' \
                'days worked: 2.00\n'

            self.assertEqual(actual_output.getvalue(), expected_output)

        finally:
            # TODO move to tearDown
            sys.stdout = sys.__stdout__

            locale.setlocale(locale.LC_TIME, default_locale)

    @patch('sys.stdout', new_callable=io.StringIO)
    @patch('togglu.list_timesheet.ListTimesheet')
    def test_days_worked(self, list_timesheet, output):
        one_hour = 1000 * 60 * 60

        list_timesheet.execute.return_value = TimesheetResponse([
            TimesheetDateEntryResponse(date.fromisoformat("2018-12-27"), [
                TimesheetClientEntryResponse("enicious", 2.5 * one_hour),
                TimesheetClientEntryResponse("frontile", 4 * one_hour)
            ]),
            TimesheetDateEntryResponse(date.fromisoformat("2018-12-28"), [
                TimesheetClientEntryResponse("enicious", 1 * one_hour)
            ])
        ], 2, 7.50 * one_hour)

        sut = TimesheetConsoleRenderer(list_timesheet)
        workspace_id = 1234
        sut.render(workspace_id, days_only=True)

        self.assertEqual(output.getvalue(), '2\n')

    @patch('sys.stdout', new_callable=io.StringIO)
    @patch('togglu.list_timesheet.ListTimesheet')
    def test_days_worked_empty(self, list_timesheet, output):
        list_timesheet.execute.return_value = TimesheetResponse([], 0, 0)

        sut = TimesheetConsoleRenderer(list_timesheet)
        workspace_id = 1234
        sut.render(workspace_id, days_only=True)

        self.assertEqual(output.getvalue(), '0\n')
