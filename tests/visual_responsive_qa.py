"""Production Atlas route, bilingual, pixel/reflow and axe acceptance."""
import sys
from rivraq.tests.atlas_browser_qa import matrix
def main():
    return matrix(sys.argv[1])
if __name__=='__main__':raise SystemExit(main())
