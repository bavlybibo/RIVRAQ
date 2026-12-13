"""Real Chromium map consent, projection and request lifecycle gate."""
import sys
from rivraq.tests.atlas_browser_qa import map_lifecycle
def main():
    return map_lifecycle(sys.argv[1])
if __name__=='__main__':raise SystemExit(main())
