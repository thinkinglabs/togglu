import sys


def main():
    from .togglu import CLI

    CLI(sys.argv[1:]).execute()
