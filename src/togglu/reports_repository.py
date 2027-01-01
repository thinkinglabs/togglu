import requests

from togglu.constants import REPORTS_URL
from togglu.timesheet import TimeEntries, TimeEntry


class ReportsRepository:

    def __init__(self, base_url=REPORTS_URL, config=None):
        self.base_url = base_url
        self.config = config

    def detailed_report(self, workspace_id, since=None, until=None, client_id=None, tag_id=None):
        params = {}
        if since:
            params["start_date"] = since
        if until:
            params["end_date"] = until
        if client_id:
            params["client_ids"] = [int(client_id)]
        if tag_id:
            params["tag_ids"] = [int(tag_id)]

        reports_url = f"{self.base_url}/workspace/{workspace_id}"

        time_entries = TimeEntries()
        detailed_report = self._reports(reports_url, 'search/time_entries', 'POST', params)
        for entry in detailed_report:
            time_entries.append(to_time_entry(entry))

        return time_entries

    def _reports(self, base_url, request_uri, method, params={},
                 headers={'content-type': 'application/json'}):
        """
        Makes an HTTP request to the Reports API of toggl.com. Returns a dictionary.
        """
        url = "{}/{}".format(base_url, request_uri)
        params["user_agent"] = "togglu"
        auth = self.config.get_auth() if self.config else None
        try:
            all_entries = []
            first_row_number = 1
            payload = params.copy()
            while True:
                payload['first_row_number'] = first_row_number
                if method == 'POST':
                    response = requests.post(url, auth=auth, json=payload, headers=headers)
                else:
                    raise NotImplementedError('HTTP method "{}" not implemented.'.format(method))

                if not response.ok:
                    print(f"Status: {response.status_code}")
                    print(f"Details: {response.text}")
                    response.raise_for_status()  # raise exception on error
                print(f"Response: {response.text}")
                entries = response.json()
                if not entries:
                    break
                all_entries.extend(entries)

                next_row = response.headers.get('X-Next-Row-Number')
                print(f"Next row: {next_row}")
                if not next_row:
                    break
                first_row_number = int(next_row)

            return all_entries
        except requests.exceptions.RequestException as e:
            print(f"Error: {e}")
            if response:
                print(response.text)
            raise Exception from e


def to_time_entry(detailed_report_entry):
    return TimeEntry(
        detailed_report_entry['project_id'],
        detailed_report_entry['time_entries'][0]['start'],
        detailed_report_entry['time_entries'][0]['seconds']
    )
