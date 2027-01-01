
from togglu.list_timesheet import TimesheetQuery


class TimesheetConsoleRenderer():

    def __init__(self, list_timesheet):
        self.list_timesheet = list_timesheet

    def render(self, workspace_id, since=None, until=None, client_id=None, tag_id=None, *, days_only=False):

        result = self.list_timesheet.execute(TimesheetQuery(workspace_id, since, until, client_id, tag_id))

        if days_only:
            print(result.get_days_worked())
            return

        for date_entry in result.entries:
            for client_entry in date_entry.entries:
                client_name = client_entry.client_name
                if client_name is None:
                    client_name = '(no client)'
                print(
                    f'{date_entry.date.strftime("%x"):<10} | '
                    f'{client_name:<30} | '
                    f'{client_entry.duration / 1000 / 60 / 60:=10.2f}'
                )

        print(f'total hours: {result.get_duration() / 1000 / 60 / 60:=4.2f}')
        print(f'days worked: {result.get_days_worked():=4.2f}')
