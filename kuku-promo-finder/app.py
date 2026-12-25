import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from promo_finder.ui.app import main

main()
