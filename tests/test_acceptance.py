#!/usr/bin/env python3

import unittest
import os
import io
import locale
import sys
import configparser as ConfigParser
from contextlib import redirect_stdout
from unittest.mock import patch

from .helpers.http import mock_http_server
from .helpers.http import WorkspacesRequestHandler, DetailedReportPaginationRequestHandler

from .context import togglu
from togglu import main, togglu


class TestTogglU(unittest.TestCase):

    cfg_file = '/tmp/togglrc'

    def setUp(self):
        # TODO: replace by Config.create_empty_config()
        cfg = ConfigParser.RawConfigParser()
        cfg.add_section('auth')
        cfg.set('auth', 'api_token', 'your_api_token')
        with open(os.path.expanduser(self.cfg_file), 'w') as cfgfile:
            cfg.write(cfgfile)

    def tearDown(self):
        os.remove(os.path.expanduser(self.cfg_file))

    def test_workspaces(self):
        mock_server_port = mock_http_server(WorkspacesRequestHandler)

        stub_url = f'http://localhost:{mock_server_port}'

        try:
            actual_output = io.StringIO()
            sys.stdout = actual_output

            cli = togglu.CLI(['--config', self.cfg_file, '--toggl-url', stub_url, 'workspaces'])
            cli.execute()

            expected_output = "1234567:workspace 1\n2345678:workspace 2\n3456789:workspace 3\n"
            self.assertEqual(actual_output.getvalue(), expected_output)
        finally:
            sys.stdout = sys.__stdout__

    def test_days_worked_counts_dates_across_pages(self):
        port = mock_http_server(DetailedReportPaginationRequestHandler)
        argv = [
            'togglu', '--config', self.cfg_file, '--reports-url', f'http://localhost:{port}',
            'days-worked', '--workspace-id', '123', '--since', '2018-11-01', '--until', '2018-12-31'
        ]

        with patch.object(sys, 'argv', argv), redirect_stdout(io.StringIO()) as output:
            main()

        self.assertEqual(output.getvalue(), '4\n')

    @patch('togglu.reports_repository.requests.get')
    def test_days_worked_empty_range(self, get):
        get.return_value.text = '{"total_count": 0, "per_page": 50, "data": []}'
        cli = togglu.CLI([
            '--config', self.cfg_file, 'days-worked', '--workspace-id', '123',
            '--since', '2018-11-01', '--until', '2018-11-30', '--client-id', '456', '--tag-id', '789'
        ])

        with redirect_stdout(io.StringIO()) as output:
            cli.execute()

        self.assertEqual(output.getvalue(), '0\n')
        self.assertEqual(get.call_count, 1)
        self.assertEqual(get.call_args.args[0], 'https://api.track.toggl.com/reports/api/v2/details')
        self.assertEqual(get.call_args.kwargs['params'], {
            'workspace_id': '123', 'since': '2018-11-01', 'until': '2018-11-30',
            'client_ids': '456', 'tag_ids': '789', 'page': 1, 'user_agent': 'togglu'
        })

    def test_timesheet(self):
        mock_server_port = mock_http_server(DetailedReportPaginationRequestHandler)

        stub_url = f'http://localhost:{mock_server_port}'

        self.maxDiff = None
        default_locale = locale.getdefaultlocale()

        try:
            locale.setlocale(locale.LC_TIME, 'en_US.UTF-8')
            actual_output = io.StringIO()
            sys.stdout = actual_output

            cli = togglu.CLI(
                ['--config', self.cfg_file, '--reports-url', stub_url, 'timesheet', '--workspace-id', '123'])
            cli.execute()

            expected_output = \
                '12/06/2018 | Kaloo                          |       1.90\n' \
                '12/05/2018 | VooFix                         |       8.14\n' \
                '11/23/2018 | VooFix                         |       8.54\n' \
                '11/11/2018 | Wikimba                        |       0.11\n' \
                '11/11/2018 | Kwimbee                        |       0.05\n' \
                'total hours: 18.74\n' \
                'days worked: 4.00\n'
            self.assertEqual(actual_output.getvalue(), expected_output)
        finally:
            sys.stdout = sys.__stdout__
            locale.setlocale(locale.LC_TIME, default_locale)


if __name__ == '__main__':
    unittest.main()
