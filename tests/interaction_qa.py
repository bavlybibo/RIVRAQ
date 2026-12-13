"""Actual Atlas journeys; failures/imports are explicitly synthetic."""
import argparse
from rivraq.tests.atlas_browser_qa import journeys
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base');p.add_argument('--online-map',action='store_true')
    a=p.parse_args(argv)
    if not a.base.startswith('http://127.0.0.1:'):p.error('Use isolated loopback QA instance')
    return journeys(a.base,a.online_map)
if __name__=='__main__':raise SystemExit(main())
